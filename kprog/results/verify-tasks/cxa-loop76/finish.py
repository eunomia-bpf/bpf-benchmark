"""Finish serial ARM64 frame measurement, first observations, and landings."""
import csv
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw/cxa-loop74')
OUT = Path('/workspaces/kprog-raw/cxa-loop76')
WORK = Path('/var/tmp/kprog-worktrees/kprog-cxa-loop74')
SCRATCH = Path('/var/tmp/kprog-tmp/cxa-loop74')
sys.path.insert(0, '/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex


def record(stage, **data):
    item = dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(), stage=stage, **data)
    with (OUT / 'progress.jsonl').open('a') as f:
        f.write(json.dumps(item) + '\n')


def active(pid):
    path = Path('/proc') / str(pid) / 'stat'
    try:
        return path.read_text().split()[2] != 'Z'
    except FileNotFoundError:
        return False


def guest_running():
    for proc in Path('/proc').iterdir():
        if not proc.name.isdecimal():
            continue
        try:
            text = (proc / 'cmdline').read_bytes()
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        if text.startswith(b'qemu-system-aarch64') and b'kprog-ck/build-arm64' in text:
            return True
    return False


def frames(row):
    key = row[0] + '-' + row[2]
    artifact = json.loads((RAW / 'gen' / key / 'artifacts.json').read_text())
    mir = SCRATCH / 'retained' / key / 'trusted_arm64.bpf.ordered.mir'
    if not mir.exists():
        record('ordered MIR capture absent', request=key)
        return None
    if not WORK.exists():
        record('source saved before frame measurement', request=key)
        return None
    sys.path[:0] = [str(WORK / 'kprog'), str(WORK / 'kprog/arm64/micro-prog')]
    from arm64_frame_layout import frame_measurement_mir
    directory = SCRATCH / 'measurement' / key
    directory.mkdir(parents=True, exist_ok=True)
    source, target = directory / 'input.mir', directory / 'frame.mir'
    source.write_text(frame_measurement_mir(mir.read_text()))
    cmd = ['llc-18', '-O2', '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096',
           '-basic-block-sections=labels', '-non-global-value-max-name-size=4294967295',
           '-start-before=prologepilog', '-stop-after=prologepilog', str(source), '-o', str(target)]
    with (OUT / (key + '.frame.log')).open('w') as log:
        subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, check=True)
    functions = {}
    for document in target.read_text().split('\n---\n'):
        size = re.search(r'^  stackSize: +(\d+)$', document, re.M)
        name = re.search(r'^name: +(\S+)', document, re.M)
        if size and name:
            calls = set(re.findall(r'\b(?:JAL|CALL) +@([A-Za-z0-9_$.-]+)', document.split('body:             |', 1)[-1]))
            functions[name[1].strip('"')] = int(size[1]), calls
    def depth(name, visited=frozenset()):
        if name in visited:
            raise ValueError('recursive frame graph')
        size, calls = functions[name]
        return ((size + 31) // 32) * 32 + max((depth(c, visited | {name}) for c in calls if c in functions), default=0)
    result = dict(request=key, sizes=[s for s, c in functions.values()],
                  combined_bytes=depth(artifact['simulator_program']))
    (OUT / (key + '.frame.json')).write_text(json.dumps(result, indent=2) + '\n')
    source.unlink()
    target.unlink()
    directory.rmdir()
    record('frame measured', **result)
    return result


def context(row):
    key = row[0] + '-' + row[2]
    prior = [r for r in csv.DictReader(vindex.INDEX.open(), delimiter='\t') if r['request'] == key]
    if not prior:
        raise ValueError('recorded load context absent for ' + key)
    reference = json.loads(prior[-1]['context'])
    artifact = json.loads((RAW / 'gen' / key / 'artifacts.json').read_text())
    binary = Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
    result = vindex.request_context(row, artifact, hashlib.sha256(binary.read_bytes()).hexdigest(),
                                   reference['inner_shapes'], reference['globals'])
    path = OUT / (key + '.context.json')
    path.write_text(json.dumps(result, indent=2) + '\n')
    inner = OUT / 'inner'
    inner.mkdir(exist_ok=True)
    (inner / (key + '.json')).write_text(json.dumps(reference['inner_shapes']) + '\n')
    return result


def associate(row, obj, artifact, ctx, log, verdict):
    associated = []
    index = list(csv.DictReader(vindex.INDEX.open(), delimiter='\t'))
    for twin in csv.reader(open('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv'), delimiter='\t'):
        if (twin[3] != row[3] or Path(twin[4]).read_bytes() != Path(row[4]).read_bytes()
                or Path(twin[5]).read_bytes() != Path(row[5]).read_bytes()):
            continue
        key = twin[0] + '-' + twin[2]
        prior = [r for r in index if r['request'] == key]
        if not prior:
            associated.append(dict(request=key, status='recorded load context absent'))
            continue
        reference = json.loads(prior[-1]['context'])
        candidate = vindex.request_context(twin, artifact, ctx['verify_b_sha256'], reference['inner_shapes'], ctx['globals'])
        if vindex.load_inputs(candidate) != vindex.load_inputs(ctx):
            associated.append(dict(request=key, status='different recorded load inputs'))
            continue
        observation = vindex.add(obj, candidate, verdict, log, 'cxa-loop74')
        associated.append(dict(request=key, verdict=verdict, observation=observation))
    target = OUT / (row[2] + '.associations.json')
    target.write_text(json.dumps(associated, indent=2) + '\n')
    record('exact twins associated', request=row[0] + '-' + row[2], verdict=verdict, count=len(associated))


def observe(row):
    key = row[0] + '-' + row[2]
    directory = RAW / 'gen' / key
    info = json.loads((directory / 'gen.json').read_text())
    artifact = json.loads((directory / 'artifacts.json').read_text())
    obj = directory / 'trusted_arm64.bpf.o'
    ctx = context(row)
    prior = [r for r in csv.DictReader(vindex.INDEX.open(), delimiter='\t') if r['request'] == key and r['verdict'] in ('accepted', 'refused')]
    if prior:
        old = prior[-1]
        comparison = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py', old['object'], str(obj)], stdin=subprocess.DEVNULL, text=True, capture_output=True, check=True)
        (OUT / (key + '.comparison.txt')).write_text(comparison.stdout)
        if comparison.stdout.startswith('same '):
            retained = vindex.lookup(obj, ctx)
            if retained.get('match'):
                record('retained observation', request=key, verdict=retained['verdict'], log=retained['log'])
                return retained['verdict'], retained['log'], ctx, obj, artifact
    claim = vindex.claim(obj, ctx, 'cxa-loop74')
    (OUT / (key + '.claim.json')).write_text(json.dumps(claim, indent=2) + '\n')
    if claim.get('match'):
        return claim['verdict'], claim['log'], ctx, obj, artifact
    if not claim.get('claimed'):
        record('claim deferred', request=key, detail=claim)
        return None
    req = OUT / (row[2] + '.tsv')
    req.write_text('\t'.join(row) + '\n')
    output = OUT / ('verdicts-' + row[2])
    env = dict(os.environ, REQ=str(req), INNER=str(OUT / 'inner'), CPUS='8-9', VCPUS='2', MEM='16G')
    record('first load', request=key, producer_commit=info['source_commit'])
    with (OUT / (key + '.guest.log')).open('w') as log:
        subprocess.run([str(ROOT / 'kprog/verify/run_guest_arm64.sh'), '1', str(RAW / 'gen'), str(output)],
                       env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, check=True)
    result = json.loads((output / (key + '.json')).read_text())
    logfile = str(output / (key + '.log.gz'))
    vindex.add(obj, ctx, result['status'], logfile, 'cxa-loop74')
    record('observation', request=key, verdict=result['status'], log=logfile)
    return result['status'], logfile, ctx, obj, artifact


def main():
    record('continuation started', generation_pid=311027, prior_controller_pid=299100)
    while active(311027):
        time.sleep(5)
    rows = list(csv.reader((RAW / 'requests.tsv').open(), delimiter='\t'))
    ready = []
    for row in rows:
        key = row[0] + '-' + row[2]
        info = json.loads((RAW / 'gen' / key / 'gen.json').read_text())
        if info['status'] != 'generated':
            record('generation outcome', request=key, detail=info)
            continue
        measured = frames(row)
        if measured is not None and measured['combined_bytes'] <= 512:
            ready.append(row)
    if not ready:
        record("no fitting generated requests")
        return
    # The earlier serial controller owns the current guest queue. Preserve
    # its completed observations before starting any subsequent first load.
    while active(299100) or guest_running():
        time.sleep(10)
    landed = None
    for row in ready:
        accepted = {r['request'] for r in csv.DictReader(vindex.INDEX.open(), delimiter='\t') if r['verdict'] == 'accepted'}
        if row[0] + '-' + row[2] in accepted:
            record('retained acceptance', request=row[0] + '-' + row[2])
            continue
        observation = observe(row)
        if observation is None:
            continue
        verdict, log, ctx, obj, artifact = observation
        if verdict == 'accepted' and landed is None:
            if WORK.exists():
                with (OUT / 'land.log').open('w') as stream:
                    result = subprocess.run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'land', 'cxa-loop74'], stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
                if result.returncode == 0:
                    landed = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
                    record('landed', commit=landed)
            if landed is None:
                record('acceptance retained; source landing required', producer_commit='e419b73982b7c272116858ce21c88fb761515e22')
        if verdict == 'refused' or verdict == 'accepted' and landed is not None:
            associate(row, obj, artifact, ctx, log, verdict)
    record('prepared continuation complete', landed_commit=landed)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        record('continuation error', exception=repr(error))
        raise
