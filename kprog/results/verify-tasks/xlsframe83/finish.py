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

root = Path('/workspaces/kprog-raw/xlsframe83')
worktree = Path('/var/tmp/kprog-worktrees/kprog-xlsframe83')
shared = Path('/workspaces/repository')
tools = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
task = 'xlsframe83'
key = 'x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
candidate = '0f1b358e2d'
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


status('generation running; immutable frame definitions candidate')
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
    measurement_path = root / 'coloring-measurements.json'
    measurement = json.loads(measurement_path.read_text()) if measurement_path.exists() else None
    assert run(['python3', '/workspaces/kprog-raw/xlsframe59/frames.py', binary], 'frames') == 0
    frame = json.loads((root / 'frames.log').read_text())
    old = Path('/workspaces/kprog-raw/xlsframe82/gen') / key / binary.name
    assert run(['python3', tools / 'bsame.py', old, binary], 'bsame') == 0
    context = root / 'context.json'
    shutil.copyfile('/workspaces/kprog-raw/xlsframe77/context.json', context)
    if (root / 'bsame.log').read_text().startswith('same'):
        verdict = 'refused'
        outcome = 'same B; retained refusal; zero loads'
        run(['python3', tools / 'vindex.py', 'lookup', binary, context], 'lookup')
        retained = json.loads((root / 'lookup.log').read_text())
        run(['python3', tools / 'vlog.py', retained['log']], 'summary')
        instruction, processed = 3, 4
    else:
        code = run(['python3', tools / 'vindex.py', 'claim', binary, context, task], 'claim')
        if code == 0:
            retained = json.loads((root / 'claim.log').read_text())
            verdict = retained.get('verdict') or retained.get('status')
            outcome = 'retained verdict; zero loads'
            if retained.get('log'):
                run(['python3', tools / 'vlog.py', retained['log']], 'summary')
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
            summary = (root / 'summary.log').read_text()
            match = re.search(r'\tB(\d+)\t', summary)
            if match: instruction = int(match[1])
            with gzip.open(log, 'rt', errors='replace') as stream:
                for line in stream:
                    match = re.search(r'processed (\d+) insns', line)
                    if match: processed = int(match[1])
            outcome = 'changed B ' + verdict + '; one load; indexed'
    if (root / 'summary.log').exists():
        summary = (root / 'summary.log').read_text()
        match = re.search(r'\tB(\d+)\t', summary)
        if match: instruction = int(match[1])
        match = re.search(r'processed=(\d+)', summary)
        if match: processed = int(match[1])
    if verdict == 'accepted':
        assert run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'land', task], 'land') == 0, 'landing requires continuation'
        landed = True
    else:
        assert run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'drop', task], 'drop') == 0, 'save/drop requires continuation'
except Exception as exception:
    error = str(exception)
    if worktree.exists():
        run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'drop', task], 'drop')
try:
    descriptor = os.pidfd_open(int((root / 'measure-candidate.pid').read_text()))
    select.select([descriptor], [], [])
    os.close(descriptor)
except ProcessLookupError:
    pass
status((outcome or 'pipeline incomplete') + ('; ' + error if error else ''))
promoted = None
next_step = ('Continue the census on landed source.' if landed else
    ('Read the indexed retained verdict and map its first instruction to P. ' if verdict else 'Complete the missing generation or first-load step without repeating a claim. ') +
    'Use graph-analysis.json, candidate-measurements.json, rematerialized-1.json and frames.log to target the simultaneously live cells rather than change coloring order. Restore candidate ' + source + ' in a fresh wt.sh worktree; generate only post-LSEu4v, compare with this retained B, and load only changed unindexed B once.')
if instruction == 3 and frame and frame['rounded_chain'] > 512:
    cause = 'B3 is generated entry-frame initialization before P begins; no individual P instruction. The measured rounded call-chain frame exceeds 512 bytes.'
else:
    cause = 'First refusal mapping needs the indexed log and the object debug locations.' if verdict == 'refused' else 'No new refusal mapping.'
text = f'''Candidate {source}: rematerialize identical immutable definitions of a private frame cell after checking every entry path to a load executes a store. Restores saturation-order candidate 4a2155af77.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after {int(landed)} accepted / {int(not landed)} refused (named cohort; application totals belong to census).
Outcome: {outcome or 'incomplete'}.
Frames: {json.dumps(frame)}. First refusal B{instruction}; processed {processed}.
Measured cause: {cause}
Retained-input coloring measurement: {json.dumps(measurement)}. This estimate is distinct from the newly generated B frame measurement.
Checks: eleven focused immutable-definition cases passed. The retained-input graph has a 44-cell clique totaling 352 bytes, equal to its existing allocation; 64 alternate saturation orders each use 352 bytes. This graph bound applies to the offline retained MIR, not the new generated B.
Production landed: {landed}. Raw evidence: {root}.
Exact next step: {next_step}
Blocker: {error or ('none' if landed else 'no landed acceptance gain')}.
No generation or load remains in this pipeline after this receipt is written.
'''
(root / 'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xlsframe83/result.md').write_text(text)
receipt = shared / 'kprog/results/verify-tasks/xlsframe83'
receipt.mkdir(parents=True, exist_ok=True)
(receipt / 'README.md').write_text('# Immutable frame definitions\n\n' + text)
names = ['result.md', 'unit-checks.json', 'rematerialization_checks.py', 'graph-analysis.json', 'clique-origin.json', 'analyze_graph.py', 'candidate-measurements.json', 'rematerialized-1.json', 'rematerialized-2.json', 'measure_candidate.py', 'unit_checks.py', 'discriminator-analysis.json', 'discriminator_analysis.py', 'color_checks.py', 'color-checks.json', 'numeric_checks.py', 'coloring-measurements.json', 'generate.sh', 'finish.py', 'measure.py', 'measure.log', 'pipeline-status.json',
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
    shutil.rmtree('/var/tmp/kprog-tmp/xlsframe83', ignore_errors=True)
(root / 'receipt-message.txt').write_text('Record immutable frame definitions candidate outcome\n')
paths = [str(path.relative_to(shared)) for path in sorted(receipt.iterdir()) if path.is_file()]
run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh', task,
    root / 'receipt-message.txt', *paths], 'receipt-commit')
