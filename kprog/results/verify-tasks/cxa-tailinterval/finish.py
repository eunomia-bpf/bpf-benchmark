"""Preserve serial pair-scan generation, stack measurements and source."""
import csv
import datetime
import gzip
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

RAW = Path('/workspaces/kprog-raw/cxa-tailinterval')
WORK = Path('/var/tmp/kprog-worktrees/kprog-cxa-tailinterval')
SCRATCH = Path('/var/tmp/kprog-tmp/cxa-tailinterval/gen')
ROOT = Path('/workspaces/repository')
seen = {}


def active(pid):
    try:
        return (Path('/proc') / str(pid) / 'stat').read_text().split()[2] != 'Z'
    except FileNotFoundError:
        return False


def capture():
    for source in SCRATCH.glob('*/cache/.build-*/generated/*'):
        if source.name not in ('trusted_arm64.bpf.before.mir', 'trusted_arm64.bpf.ordered.mir', 'commands.jsonl'):
            continue
        try:
            stat = source.stat()
            signature = (stat.st_size, stat.st_mtime_ns)
            if seen.get(str(source)) == signature:
                continue
            key = source.relative_to(SCRATCH).parts[0]
            target = SCRATCH / 'retained' / key / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            seen[str(source)] = signature
        except FileNotFoundError:
            continue


pid = int((RAW / 'generation.pid').read_text())
while active(pid):
    capture()
    time.sleep(.25)
capture()

env = dict(os.environ, ARCH='arm64', KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with (RAW / 'control-generation.log').open('w') as output:
    arguments = ['bash', '-c', 'ulimit -v 6291456; exec "$@"', 'control',
                 'taskset', '-c', '10-11', 'python3', str(WORK / 'kprog/verify/gen.py'),
                 str(RAW / 'control.tsv'), str(RAW / 'gen'), str(SCRATCH), '1']
    process = subprocess.Popen(arguments, env=env, stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT)
    (RAW / 'control-generation.pid').write_text(str(process.pid) + '\n')
    while process.poll() is None:
        capture()
        time.sleep(.25)
capture()

spec = importlib.util.spec_from_file_location('pair_scan_frames', '/workspaces/kprog-raw/cxa-loop76/finish.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.RAW = RAW
module.OUT = RAW
module.WORK = WORK
module.SCRATCH = SCRATCH
errors = []
for row in csv.reader((RAW / 'requests.tsv').open(), delimiter='\t'):
    metadata = RAW / 'gen' / (row[0] + '-' + row[2]) / 'gen.json'
    if metadata.exists() and json.loads(metadata.read_text())['status'] == 'generated':
        try:
            module.frames(row)
        except Exception as error:
            errors.append(dict(request=row[2],error=repr(error)))

row = next(csv.reader((RAW / 'control.tsv').open(), delimiter='\t'))
key = row[0] + '-' + row[2]
old = Path('/workspaces/kprog-raw/cxa-argindex/gen') / key / 'trusted_arm64.bpf.o'
new = RAW / 'gen' / key / 'trusted_arm64.bpf.o'
comparison = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py', str(old), str(new)],
                            stdin=subprocess.DEVNULL, capture_output=True, text=True)
control = dict(request=key, comparison=comparison.stdout.strip(), returncode=comparison.returncode,
               stderr=comparison.stderr, previous_accepted_control='/workspaces/kprog-raw/cxa-argindex/accepted-control.json')
(RAW / 'accepted-control.json').write_text(json.dumps(control, indent=2) + '\n')

for source in (SCRATCH / 'retained').glob('*/*'):
    target = RAW / 'compiler-captures' / source.parent.name / (source.name + '.gz')
    target.parent.mkdir(parents=True, exist_ok=True)
    with source.open('rb') as inp, gzip.open(target, 'wb', compresslevel=3) as out:
        shutil.copyfileobj(inp, out)
with (RAW / 'worktree-drop.log').open('w') as output:
    subprocess.run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'drop', 'cxa-tailinterval'],
                   stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, check=True)
products = [p for p in SCRATCH.parent.rglob('*') if p.is_file() and not p.is_symlink()]
cleanup = dict(path=str(SCRATCH.parent), files=len(products), bytes=sum(p.stat().st_size for p in products))
(RAW / 'scratch-cleanup.json').write_text(json.dumps(cleanup, indent=2) + '\n')
shutil.rmtree(SCRATCH.parent)
complete = dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(), frame_errors=errors,
                control_generation_returncode=process.returncode, status='generation complete; checker observations pending')
(RAW / 'completion.json').write_text(json.dumps(complete, indent=2) + '\n')
