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


def finish_landing(task, row, directory, context, log):
    worktree = Path('/var/tmp/kprog-worktrees/kprog-' + task)
    landing_file = STATE / (task + '.landing.json')
    landed = json.loads(landing_file.read_text())['commit'] if landing_file.exists() else None
    if landed is None and worktree.exists():
        with (STATE / (task + '.land.log')).open('w') as stream:
            result = subprocess.run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',
                                     'land', task], stdin=subprocess.DEVNULL,
                                    stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode == 0:
            landed = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
            landing_file.write_text(json.dumps(dict(commit=landed), indent=2) + '\n')
    generation = json.loads((directory / 'gen.json').read_text())
    if landed is None:
        record(stage='acceptance retained; landing continuation required', task=task,
               request=row[0] + '-' + row[2], producer_commit=generation['source_commit'])
        return
    artifact = json.loads((directory / 'artifacts.json').read_text())
    harvest(row, directory / 'trusted_arm64.bpf.o', artifact, context, log,
            task, generation['source_commit'], landed)


def observe(job):
    task, post, gen_dir, frame_name = job
    raw = RAW / task
    row = next(row for row in csv.reader((raw / 'requests.tsv').open(), delimiter='\t')
               if row[2] == post)
    key = row[0] + '-' + post
    directory = raw / gen_dir / key
    generation = json.loads((directory / 'gen.json').read_text())
    if frame_name is not None:
        frame = json.loads((raw / frame_name).read_text())
        if isinstance(frame, list):
            frame = next(item for item in frame if item['request'] == key)
        if frame['combined_bytes'] > 512:
            record(stage='frame above 512 bytes', task=task, request=key, frame=frame)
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
    stem = task + '.' + post
    (STATE / (stem + '.context.json')).write_text(json.dumps(context, indent=2) + '\n')
    obj = directory / 'trusted_arm64.bpf.o'
    claim = vindex.claim(obj, context, task)
    (STATE / (stem + '.claim.json')).write_text(json.dumps(claim, indent=2) + '\n')
    if claim.get('match'):
        status, log = claim['verdict'], claim['log']
    elif claim.get('claimed'):
        request_file = STATE / (stem + '.load.tsv')
        request_file.write_text('\t'.join(row) + '\n')
        output = raw / ('verdicts-priority72-' + post)
        env = dict(os.environ, REQ=str(request_file), INNER=str(raw / 'inner'),
                   CPUS='8-9', VCPUS='2', MEM='16G')
        record(stage='first load', task=task, request=key,
               producer_commit=generation['source_commit'],
               verification_source_commit=subprocess.check_output(
                   ['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
               kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip())
        with (STATE / (stem + '.guest.log')).open('w') as stream:
            subprocess.run([str(ROOT / 'kprog/verify/run_guest_arm64.sh'), '1',
                            str(raw / gen_dir), str(output)], env=env,
                           stdin=subprocess.DEVNULL, stdout=stream,
                           stderr=subprocess.STDOUT, check=True)
        result = json.loads((output / (key + '.json')).read_text())
        status, log = result['status'], str(output / (key + '.log.gz'))
        vindex.add(obj, context, status, log, task)
    else:
        record(stage='claim deferred', task=task, request=key, detail=claim)
        return
    record(stage='verdict', task=task, request=key, status=status, log=log)
    if status == 'accepted':
        finish_landing(task, row, directory, context, log)


STATE.mkdir(parents=True, exist_ok=True)
record(stage='priority continuation scheduled', first_driver=283625)
while active(283625, 'cxa-arg64/verify-first.py') or guests():
    time.sleep(10)
first_raw = RAW / 'cxa-arg64'
first = json.loads((first_raw / 'first-observation.json').read_text())
record(stage='earlier argument observation retained', observation=first)
if first['status'] == 'accepted':
    row = next(csv.reader((first_raw / 'requests.tsv').open(), delimiter='\t'))
    context = json.loads((first_raw / 'first-context.json').read_text())
    finish_landing('cxa-arg64', row, first_raw / 'gen' / first['request'], context, first['log'])

prefix = 'arm64_qemu_corpus_19700101_000003_665543-'
jobs = [
    ('cxa-arg72', 'post-7Jk1zZ', 'gen', prefix + 'post-7Jk1zZ.frame.json'),
    ('cxa-arg72', 'post-JJoagQ', 'gen', prefix + 'post-JJoagQ.frame.json'),
    ('cxa-count15', 'post-5sOQk2', 'gen-next', None),
    ('cxa-event65', 'post-3JT6pR', 'gen', 'frames.json'),
    ('cxa-event65', 'post-7d0EC6', 'gen', 'frames.json'),
    ('cxa-ret66', 'post-fSeJSO', 'gen', 'frame-result.json'),
    ('cxa-count15', 'post-Z9ztjU', 'gen-copy-next', 'copy-frame-result.json'),
    ('cxa-exec68', 'post-vSeBHs', 'gen', 'frame-result.json'),
    ('cxa-tail70', 'post-xKDiTz', 'gen', 'frame-result.json'),
]
while jobs:
    accepted = {item['request'] for item in csv.DictReader(vindex.INDEX.open(), delimiter='\t')
                if item['verdict'] == 'accepted'}
    ready = []
    for job in list(jobs):
        task, post, gen_dir, frame_name = job
        raw = RAW / task
        row = next(row for row in csv.reader((raw / 'requests.tsv').open(), delimiter='\t')
                   if row[2] == post)
        key = row[0] + '-' + post
        if key in accepted:
            record(stage='retained acceptance; no load', task=task, request=key)
            jobs.remove(job)
            continue
        generated = raw / gen_dir / key / 'gen.json'
        if generated.exists() and (frame_name is None or (raw / frame_name).exists()):
            info = json.loads(generated.read_text())
            if info['status'] == 'generated':
                ready.append(job)
            else:
                record(stage='generation outcome', task=task, request=key, generation=info)
                jobs.remove(job)
    if ready:
        observe(ready[0])
        jobs.remove(ready[0])
    elif jobs:
        if active(298361, 'cxa-arg72/generate.py'):
            time.sleep(10)
        else:
            record(stage='remaining inputs need continuation', jobs=jobs)
            raise SystemExit(1)
record(stage='prepared observations complete')
