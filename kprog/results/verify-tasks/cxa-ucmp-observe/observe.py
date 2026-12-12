"""Observe the prepared AArch64 joined word comparison in serial order."""
import csv
import datetime
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, '/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex

ROOT = Path('/workspaces/repository')
RAW = Path('/workspaces/kprog-raw/cxa-ucmp14')
OUT = Path('/workspaces/kprog-raw/cxa-ucmp-observe')
TASK = 'cxa-ucmp14'


def record(**item):
    item['time'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with (OUT / 'progress.jsonl').open('a') as stream:
        stream.write(json.dumps(item) + '\n')


def associate(row, directory, context, log, landed):
    cohort = csv.reader(Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').open(), delimiter='\t')
    indexed = list(csv.DictReader(vindex.INDEX.open(), delimiter='\t'))
    artifact = json.loads((directory / 'artifacts.json').read_text())
    associated = []
    for twin in cohort:
        if (twin[3] != row[3] or Path(twin[4]).read_bytes() != Path(row[4]).read_bytes()
                or Path(twin[5]).read_bytes() != Path(row[5]).read_bytes()):
            continue
        key = twin[0] + '-' + twin[2]
        previous = [item for item in indexed if item['request'] == key]
        if not previous:
            record(stage='recorded context absent', request=key)
            continue
        reference = json.loads(previous[-1]['context'])
        candidate = vindex.request_context(twin, artifact, context['verify_b_sha256'],
                                          reference['inner_shapes'], context['globals'])
        if vindex.load_inputs(candidate) != vindex.load_inputs(context):
            record(stage='different recorded load inputs', request=key)
            continue
        observation = vindex.add(directory / 'trusted_arm64.bpf.o', candidate, 'accepted', log, TASK)
        associated.append(dict(request=key, observation=observation))
    result = dict(landed_commit=landed, producer_commit=json.loads((directory / 'gen.json').read_text())['source_commit'],
                  records=associated)
    (OUT / 'harvest.json').write_text(json.dumps(result, indent=2) + '\n')
    record(stage='associated', requests=[item['request'] for item in associated], landed_commit=landed)


def main():
    OUT.mkdir(exist_ok=True)
    rows = list(csv.reader((RAW / 'generate.tsv').open(), delimiter='\t'))
    for row in rows:
        key = row[0] + '-' + row[2]
        generated = Path('/workspaces/kprog-raw/cxa-countinit/gen') if row[2] == 'post-5sOQk2' else RAW / 'gen'
        directory = generated / key
        context = json.loads((RAW / (key + '.context.json')).read_text())
        obj = directory / 'trusted_arm64.bpf.o'
        claim = vindex.claim(obj, context, TASK)
        record(stage='claim', request=key, detail=claim)
        if claim.get('match'):
            status, log = claim['verdict'], claim['log']
        elif claim.get('claimed'):
            inner = OUT / 'inner'
            inner.mkdir(exist_ok=True)
            (inner / (key + '.json')).write_text(json.dumps(context['inner_shapes']) + '\n')
            request = OUT / (row[2] + '.tsv')
            request.write_text('\t'.join(row) + '\n')
            output = OUT / ('verdicts-' + row[2])
            env = dict(os.environ, REQ=str(request), INNER=str(inner), CPUS='8-9', VCPUS='2', MEM='16G')
            record(stage='first load', request=key,
                   producer_commit=json.loads((directory / 'gen.json').read_text())['source_commit'],
                   verification_source_commit=subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
                   kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip())
            with (OUT / (row[2] + '.guest.log')).open('w') as stream:
                subprocess.run([str(ROOT / 'kprog/verify/run_guest_arm64.sh'), '1', str(generated), str(output)],
                               env=env, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, check=True)
            result = json.loads((output / (key + '.json')).read_text())
            status, log = result['status'], str(output / (key + '.log.gz'))
            vindex.add(obj, context, status, log, TASK)
        else:
            record(stage='claim deferred', request=key)
            continue
        record(stage='observation', request=key, status=status, log=log)
        if status != 'accepted' or row[2] != 'post-5sOQk2':
            continue
        worktree = Path('/var/tmp/kprog-worktrees/kprog-' + TASK)
        if not worktree.exists():
            record(stage='acceptance retained; source landing pending', request=key,
                   saved_source=str(OUT / 'candidate-source.patch'))
            continue
        with (OUT / 'land.log').open('w') as stream:
            landing = subprocess.run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'land', TASK],
                                     stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT)
        if landing.returncode:
            record(stage='acceptance retained; landing continuation required', request=key)
            continue
        landed = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
        associate(row, directory, context, log, landed)
    record(stage='prepared observations complete')


if __name__ == '__main__':
    main()
