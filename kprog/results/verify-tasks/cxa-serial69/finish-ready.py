"""Observe prepared ARM64 candidates serially after the larger families."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw')
STATE = RAW / 'cxa-serial69'
sys.path.insert(0, '/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex


def record(**values):
    with (STATE / 'progress.jsonl').open('a') as stream:
        stream.write(json.dumps(values) + '\n')


def active(pid, marker):
    try:
        return marker.encode() in Path('/proc', str(pid), 'cmdline').read_bytes()
    except FileNotFoundError:
        return False


def guests():
    for entry in Path('/proc').iterdir():
        if not entry.name.isdecimal():
            continue
        if active(entry.name, 'qemu-system-aarch64') and active(
                entry.name, '/workspaces/.agent-state/kprog-ck/build-arm64/'):
            return True
    return False


def harvest(row, obj, artifact, context, log, task, producer, landed):
    cohort = list(csv.reader((RAW / 'verify-arm64-20261202/requests.tsv').open(), delimiter='\t'))
    index = list(csv.DictReader(vindex.INDEX.open(), delimiter='\t'))
    associated = []
    for twin in cohort:
        if (twin[3] != row[3] or Path(twin[4]).read_bytes() != Path(row[4]).read_bytes()
                or Path(twin[5]).read_bytes() != Path(row[5]).read_bytes()):
            continue
        key = twin[0] + '-' + twin[2]
        prior = [item for item in index if item['request'] == key]
        if not prior:
            associated.append(dict(request=key, status='recorded context absent'))
            continue
        reference = json.loads(prior[-1]['context'])
        candidate = vindex.request_context(twin, artifact, context['verify_b_sha256'],
                                          reference['inner_shapes'], context['globals'])
        if vindex.load_inputs(candidate) != vindex.load_inputs(context):
            associated.append(dict(request=key, status='different recorded load inputs'))
            continue
        observation = vindex.add(obj, candidate, 'accepted', log, task)
        associated.append(dict(request=key, status='accepted', observation=observation))
    result = dict(task=task, producer_commit=producer, landed_commit=landed, records=associated)
    (STATE / (task + '.' + row[2] + '.harvest.json')).write_text(json.dumps(result, indent=2) + '\n')
    record(stage='harvested', **result)


def harvest_landed_argument_family():
    """Keep the original B identity when the recorded landing rebases its source."""
    raw = RAW / 'cxa-arg64'
    progress = raw / 'progress.jsonl'
    if not progress.exists():
        return
    landings = [json.loads(line) for line in progress.read_text().splitlines()
                if json.loads(line).get('stage') == 'landed']
    if not landings:
        return
    landed = landings[-1]['commit']
    observations = json.loads((raw / 'observations.json').read_text())
    rows = list(csv.reader((raw / 'requests.tsv').open(), delimiter='\t'))
    index = list(csv.DictReader(vindex.INDEX.open(), delimiter='\t'))
    for observed in observations:
        if observed['status'] != 'accepted':
            continue
        row = next(row for row in rows if row[0] + '-' + row[2] == observed['request'])
        directory = raw / 'gen' / observed['request']
        obj = directory / 'trusted_arm64.bpf.o'
        retained = next(item for item in reversed(index)
                        if item['request'] == observed['request']
                        and item['task'] == 'cxa-arg64' and item['verdict'] == 'accepted'
                        and item['object'] == str(obj) and item['log'] == observed['log'])
        context = json.loads(retained['context'])
        artifact = json.loads((directory / 'artifacts.json').read_text())
        producer = json.loads((directory / 'gen.json').read_text())['source_commit']
        harvest(row, obj, artifact, context, observed['log'], 'cxa-arg64', producer, landed)


def observe(task, request_file, gen_dir, frame_file):
    raw = RAW / task
    row = next(csv.reader((raw / request_file).open(), delimiter='\t'))
    key = row[0] + '-' + row[2]
    directory = raw / gen_dir / key
    generation = json.loads((directory / 'gen.json').read_text())
    if generation['status'] != 'generated':
        record(stage='generation outcome', task=task, generation=generation)
        return
    frame = json.loads((raw / frame_file).read_text())
    if frame['combined_bytes'] > 512:
        record(stage='frame above 512 bytes', task=task, frame=frame)
        return
    artifact = json.loads((directory / 'artifacts.json').read_text())
    prior = [item for item in csv.DictReader(vindex.INDEX.open(), delimiter='\t')
             if item['request'] == key]
    reference = json.loads(prior[-1]['context'])
    binary = RAW / 'verify-arm64-20261202/bin/verify-b'
    context = vindex.request_context(row, artifact, hashlib.sha256(binary.read_bytes()).hexdigest(),
                                    reference['inner_shapes'], reference['globals'])
    (raw / 'inner').mkdir(exist_ok=True)
    (raw / 'inner' / (key + '.json')).write_text(json.dumps(reference['inner_shapes']) + '\n')
    (STATE / (task + '.context.json')).write_text(json.dumps(context, indent=2) + '\n')
    obj = directory / 'trusted_arm64.bpf.o'
    claim = vindex.claim(obj, context, task)
    (STATE / (task + '.claim.json')).write_text(json.dumps(claim, indent=2) + '\n')
    if claim.get('match'):
        status, log = claim['verdict'], claim['log']
    elif claim.get('claimed'):
        output = raw / 'verdicts-serial69'
        env = dict(os.environ, REQ=str(raw / request_file), INNER=str(raw / 'inner'),
                   CPUS='8-9', VCPUS='2', MEM='16G')
        record(stage='first load', task=task, request=key, producer_commit=generation['source_commit'],
               verification_source_commit=subprocess.check_output(
                   ['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
               kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip())
        with (raw / 'serial69.guest.log').open('w') as stream:
            subprocess.run([str(ROOT / 'kprog/verify/run_guest_arm64.sh'), '1',
                            str(raw / gen_dir), str(output)], env=env,
                           stdin=subprocess.DEVNULL, stdout=stream,
                           stderr=subprocess.STDOUT, check=True)
        result = json.loads((output / (key + '.json')).read_text())
        status, log = result['status'], str(output / (key + '.log.gz'))
        vindex.add(obj, context, status, log, task)
    else:
        record(stage='claim deferred', task=task, detail=claim)
        return
    record(stage='verdict', task=task, request=key, status=status, log=log)
    if status != 'accepted':
        return
    worktree = Path('/var/tmp/kprog-worktrees/kprog-' + task)
    landed = None
    if worktree.exists():
        with (STATE / (task + '.land.log')).open('w') as stream:
            result = subprocess.run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',
                                     'land', task], stdin=subprocess.DEVNULL,
                                    stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode == 0:
            landed = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
    elif task == 'cxa-count15':
        for line in (raw / 'continuation.jsonl').read_text().splitlines():
            item = json.loads(line)
            if item.get('stage') == 'landed and harvested':
                landed = item['commit']
    if landed is None:
        record(stage='acceptance retained; landing continuation required', task=task,
               producer_commit=generation['source_commit'])
        return
    harvest(row, obj, artifact, context, log, task, generation['source_commit'], landed)


STATE.mkdir(parents=True, exist_ok=True)
blockers = [(283625, 'cxa-arg64/verify-first.py'), (283628, 'cxa-arg64/verify.py'),
            (282610, 'cxa-count15/continue-filter.py'), (286346, 'cxa-event65/verify.py')]
record(stage='serial continuation scheduled', blockers=[pid for pid, _ in blockers])
while any(active(pid, marker) for pid, marker in blockers) or guests():
    time.sleep(10)
harvest_landed_argument_family()
observe('cxa-ret66', 'requests.tsv', 'gen', 'frame-result.json')
observe('cxa-count15', 'copy-next.tsv', 'gen-copy-next', 'copy-frame-result.json')
while active(293715, 'cxa-exec68/generate.sh') or guests():
    time.sleep(10)
observe('cxa-exec68', 'requests.tsv', 'gen', 'frame-result.json')
while active(296039, 'cxa-tail70/generate.sh') or guests():
    time.sleep(10)
observe('cxa-tail70', 'requests.tsv', 'gen', 'frame-result.json')
record(stage='prepared observations complete')
