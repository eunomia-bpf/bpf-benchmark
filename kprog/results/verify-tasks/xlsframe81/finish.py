from pathlib import Path
import datetime
import gzip
import hashlib
import json
import os
import re
import select
import shutil
import subprocess

root = Path('/workspaces/kprog-raw/xlsframe81')
worktree = Path('/var/tmp/kprog-worktrees/kprog-xlsframe81')
shared = Path('/workspaces/repository')
tools = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
task = 'xlsframe81'
key = 'x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
candidate = 'f7c2ad722a'
binary = root / 'gen' / key / 'trusted_x86.bpf.o'


def run(arguments, name, **kwargs):
    with (root / (name + '.log')).open('w') as stream:
        process = subprocess.Popen([str(a) for a in arguments],
            cwd=worktree if worktree.exists() else shared,
            stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, **kwargs)
        (root / (name + '.pid')).write_text(str(process.pid) + '\n')
        code = process.wait()
    (root / (name + '.exit')).write_text(str(code) + '\n')
    return code


def status(text):
    (root / 'pipeline-status.json').write_text(json.dumps(dict(status=text,
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat()), indent=2) + '\n')
    print(text, flush=True)


status('generation running; interrupted candidate restored')
try:
    descriptor = os.pidfd_open(int((root / 'generate.pid').read_text()))
    select.select([descriptor], [], [])
    os.close(descriptor)
except ProcessLookupError:
    pass
verdict = None
landed = False
frame = None
error = ''
outcome = ''
measurement = None
processed = None
instruction = None
source = candidate
try:
    assert (root / 'generate.exit').read_text().strip() == '0', 'generation failed'
    generation = json.loads((binary.parent / 'gen.json').read_text())
    assert generation['status'] == 'generated', 'generation has no B'
    source = generation['source_commit']
    measurement = json.loads(Path('/workspaces/kprog-raw/xlsframe79/measured-components.json').read_text())
    assert run(['python3', '/workspaces/kprog-raw/xlsframe59/frames.py', binary], 'frames') == 0
    frame = json.loads((root / 'frames.log').read_text())
    old = Path('/workspaces/kprog-raw/xlsframe78/gen') / key / binary.name
    assert run(['python3', tools / 'bsame.py', old, binary], 'bsame') == 0
    context = root / 'context.json'
    shutil.copyfile('/workspaces/kprog-raw/xlsframe77/context.json', context)
    if (root / 'bsame.log').read_text().startswith('same'):
        verdict = 'refused'
        outcome = 'same B; retained refusal; zero loads'
        instruction, processed = 3, 4
    else:
        code = run(['python3', tools / 'vindex.py', 'claim', binary, context, task], 'claim')
        if code == 0:
            retained = json.loads((root / 'claim.log').read_text())
            verdict = retained.get('verdict') or retained.get('status')
            outcome = 'retained verdict; zero loads'
        elif code == 3:
            outcome = 'busy claim; zero loads'
        elif code != 1:
            raise RuntimeError('claim error')
        else:
            status('loading changed B once')
            identity = dict(source=source, guest_driver_source=subprocess.check_output(['git', '-C', str(shared), 'rev-parse', 'HEAD'], text=True).strip(), files={})
            for name in ['run_guest.sh', 'verify_guest.py', 'inner_shapes.py']:
                actual = (shared if name == 'verify_guest.py' else worktree) / 'kprog/verify' / name
                identity['files'][str(actual)] = hashlib.sha256(actual.read_bytes()).hexdigest()
            (root / 'verification-source-identity.json').write_text(json.dumps(identity, indent=2) + '\n')
            environment = os.environ.copy()
            environment.update(REQ='/workspaces/kprog-raw/xlsframe72/requests.tsv',
                INNER='/workspaces/kprog-raw/xlsframe5/inner', CPUS='8-11')
            run(['bash', worktree / 'kprog/verify/run_guest.sh', '1', root / 'gen', root / 'verdicts'], 'load', env=environment)
            result = root / 'verdicts' / (key + '.json')
            assert result.exists(), 'load has no verdict; claim retained'
            verdict = json.loads(result.read_text())['status']
            assert verdict in ['accepted', 'refused'], 'unexpected load result'
            log = root / 'verdicts' / (key + '.log.gz')
            assert run(['python3', tools / 'vindex.py', 'add', binary, context, verdict, log, task], 'index-add') == 0
            run(['python3', tools / 'vindex.py', 'lookup', binary, context], 'lookup')
            run(['python3', tools / 'vlog.py', log], 'summary')
            import gzip
            with gzip.open(log, 'rt', errors='replace') as stream:
                for line in stream:
                    match = re.search(r'processed (\d+) insns', line)
                    if match: processed = int(match[1])
            outcome = 'changed B ' + verdict + '; one load; indexed'
    if verdict == 'accepted':
        assert run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'land', task], 'land') == 0, 'landing requires continuation'
        landed = True
    else:
        assert run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'drop', task], 'drop') == 0, 'save/drop requires continuation'
except Exception as exception:
    error = str(exception)
    if worktree.exists():
        run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'drop', task], 'drop')
status((outcome or 'pipeline incomplete') + ('; ' + error if error else ''))
promoted = sum(len(row['baseline_array_components_now_full_width_frame']) for row in measurement['documents']) if measurement else None
next_step = ('Continue the census on landed source.' if landed else
    'Read measured-components.json and components-*.json. Use the listed production discriminator components, rather than the older post-layout MIR, to select a semantics-preserving frame allocation change. Restore candidate ' + source + ' in a new task worktree, keep the rounded chain at most 512 B, generate through gen.py, compare, and load only a changed unindexed B once.')
text = f'''Candidate {source}: restored numeric spill proof propagation from 0ea82ca30a after interrupted generation.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after {int(landed)} accepted / {int(not landed)} refused (named cohort; application totals belong to census).
Outcome: {outcome or 'incomplete'}.
Frames: {json.dumps(frame)}. New load processed count: {processed}.
Inherited production layout measurement at 0ea82ca30a: {promoted} components moved from baseline array storage into full-width frame snapshots; evidence /workspaces/kprog-raw/xlsframe79/measured-components.json. This measurement is not a new frame measurement.
Inherited refusal: B3; processed 4; generated entry-frame initialization at offset -528 before P begins; no individual P instruction. This inherited evidence applies to the new B only when bsame reports same.
Production landed: {landed}. Raw evidence: {root}.
Exact next step: {next_step}
Blocker: {error or ('none' if landed else 'no landed acceptance gain; production component measurements are retained')}.
No background generation or load remains in this pipeline.
'''
(root / 'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xlsframe81/result.md').write_text(text)
receipt = shared / 'kprog/results/verify-tasks/xlsframe81'
receipt.mkdir(parents=True, exist_ok=True)
(receipt / 'README.md').write_text('# Production scalar component measurement\n\n' + text)
names = ['result.md', 'unit-checks.json', 'unit_checks.py', 'discriminator-analysis.json', 'discriminator_analysis.py', 'generate.sh', 'finish.py', 'measure.py', 'pipeline-status.json',
    'frames.log', 'bsame.log', 'context.json', 'claim.log', 'index-add.log', 'lookup.log',
    'summary.log', 'verification-source-identity.json', 'layout-report.json',
    'observer-equivalence.json', 'measured-components.json', 'land.log', 'drop.log']
for path in [root / name for name in names] + list(root.glob('components-*.json')) + list(root.glob('*.exit')):
    if path.exists():
        shutil.copyfile(path, receipt / path.name)

if binary.parent.exists() and (binary.parent / 'gen.json').exists():
    shutil.copyfile(binary.parent / 'gen.json', receipt / 'gen.json')
if (root / 'verdicts').exists():
    for path in (root / 'verdicts').iterdir():
        if path.is_file():
            shutil.copyfile(path, receipt / path.name)
if not worktree.exists():
    shutil.rmtree('/var/tmp/kprog-tmp/xlsframe81', ignore_errors=True)
(root / 'receipt-message.txt').write_text('Record restored numeric spill candidate checker outcome\n')
paths = [str(path.relative_to(shared)) for path in sorted(receipt.iterdir()) if path.is_file()]
run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh', task,
    root / 'receipt-message.txt', *paths], 'receipt-commit')
