from pathlib import Path
import datetime, hashlib, json, os, shutil, subprocess, traceback

TASK = 'xlsframe128'
R = Path('/workspaces/kprog-raw') / TASK
W = Path('/var/tmp/kprog-worktrees') / ('kprog-' + TASK)
M = Path('/workspaces/repository')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
T = C / 'tools'
KEY = 'x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
REQ = '/workspaces/kprog-raw/xlsframe72/requests.tsv'
B = R / 'gen' / KEY / 'trusted_x86.bpf.o'
OLD = Path('/workspaces/kprog-raw/xlsframe127/gen') / KEY / B.name
source = subprocess.check_output(['git', '-C', str(W), 'rev-parse', 'HEAD'],
                                 stdin=subprocess.DEVNULL, text=True).strip()
state = dict(source=source, outcome='generation running', verdict=None,
             landed=False, error='', background_pid=os.getpid())

def persist():
    state['utc'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    (R / 'pipeline-status.json').write_text(json.dumps(state, indent=2) + '\n')

def run(args, name, **kwargs):
    with (R / (name + '.log')).open('w') as out:
        p = subprocess.Popen(list(map(str, args)), cwd=W if W.exists() else M,
                             stdin=subprocess.DEVNULL, stdout=out,
                             stderr=subprocess.STDOUT, **kwargs)
        (R / (name + '.pid')).write_text(str(p.pid) + '\n')
        rc = p.wait()
    (R / (name + '.exit')).write_text(str(rc) + '\n')
    return rc

try:
    persist()
    assert run(['bash', '-c', 'ulimit -v 6291456; exec taskset -c 12-15 python3 kprog/verify/gen.py '
                + REQ + ' ' + str(R / 'gen') + ' /var/tmp/kprog-tmp/xlsframe128/generation 1'],
               'generate') == 0, 'generation failed'
    generation = json.loads((B.parent / 'gen.json').read_text())
    assert generation['status'] == 'generated', 'generation produced no B'
    assert generation['source_commit'] == source, 'source identity differs'
    state['outcome'] = 'generated; frame analysis and comparison pending'
    persist()
    assert run(['python3', '/workspaces/kprog-raw/xlsframe59/frames.py', B],
               'frames') == 0, 'frame analysis failed'
    state['frame'] = json.loads((R / 'frames.log').read_text())
    persist()
    assert state['frame']['rounded_chain'] <= 512, 'rounded chain exceeds 512 bytes'
    assert run(['python3', T / 'bsame.py', OLD, B], 'bsame') == 0, 'comparison failed'
    context = R / 'context.json'
    if (R / 'bsame.log').read_text().startswith('same'):
        assert run(['python3', T / 'vindex.py', 'lookup', B, context], 'lookup') == 0
        retained = json.loads((R / 'lookup.log').read_text())
        state.update(verdict=retained['verdict'], outcome='same B; retained verdict; zero loads')
        if retained.get('log'):
            run(['python3', T / 'vlog.py', retained['log']], 'summary')
    else:
        rc = run(['python3', T / 'vindex.py', 'claim', B, context, TASK], 'claim')
        if rc == 0:
            retained = json.loads((R / 'claim.log').read_text())
            state.update(verdict=retained['verdict'], outcome='retained verdict; zero loads')
            if retained.get('log'):
                run(['python3', T / 'vlog.py', retained['log']], 'summary')
        elif rc == 3:
            state['outcome'] = 'busy claim; zero loads'
        elif rc != 1:
            raise RuntimeError('claim context/index error')
        else:
            identity = dict(candidate=source, shared_driver_commit=subprocess.check_output(
                ['git', '-C', str(M), 'rev-parse', 'HEAD'], stdin=subprocess.DEVNULL,
                text=True).strip(), files={})
            for p in [W / 'kprog/verify/run_guest.sh', M / 'kprog/verify/verify_guest.py',
                      W / 'kprog/verify/inner_shapes.py']:
                identity['files'][str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
            (R / 'verification-source-identity.json').write_text(json.dumps(identity, indent=2) + '\n')
            state['outcome'] = 'changed B reserved; first load running'
            persist()
            env = os.environ.copy()
            env.update(REQ=REQ, INNER='/workspaces/kprog-raw/xlsframe5/inner', CPUS='12-15')
            run(['bash', W / 'kprog/verify/run_guest.sh', '1', R / 'gen', R / 'verdicts'],
                'load', env=env)
            verdict = json.loads((R / 'verdicts' / (KEY + '.json')).read_text())
            assert verdict['status'] in ['accepted', 'refused'], 'no checker verdict; retain claim'
            state['verdict'] = verdict['status']
            log = R / 'verdicts' / (KEY + '.log.gz')
            assert run(['python3', T / 'vindex.py', 'add', B, context, verdict['status'],
                        log, TASK], 'index-add') == 0, 'index add failed'
            run(['python3', T / 'vlog.py', log], 'summary')
            state['outcome'] = 'changed B ' + verdict['status'] + '; one load; indexed'
    if state['verdict'] == 'accepted':
        assert run(['bash', C / 'wt.sh', 'land', TASK], 'land') == 0, 'landing failed'
        state['landed'] = True
        state['landed_source'] = subprocess.check_output(
            ['git', '-C', str(M), 'rev-parse', 'HEAD'], stdin=subprocess.DEVNULL,
            text=True).strip()
    else:
        assert run(['bash', C / 'wt.sh', 'drop', TASK], 'drop') == 0, 'save/drop failed'
    shutil.rmtree('/var/tmp/kprog-tmp/xlsframe128', ignore_errors=True)
except Exception as exc:
    state['error'] = str(exc)
    state['outcome'] = 'pipeline stopped'
    (R / 'pipeline-error.log').write_text(traceback.format_exc())
    if W.exists():
        run(['bash', C / 'wt.sh', 'drop', TASK], 'drop-error')

state['background_pid'] = None
persist()
next_step = ('Continue the census on landed source.' if state['landed'] else
             'Map the first-load stopping instruction through retained BTF/native proof, keep its indexed verdict, and preserve the next established native value or type. Do not reload this B.')
result = f"""Tracee post-LSEu4v proven scalar recovery type

Candidate {source} continues saved candidate f3f65beaf3. The predecessor was refused at B208126 after 16777217 processed instructions, following B205435 / 16777217 at P0x293f. BTF source line 11014 maps the new stop to P0x2a55, mov r8,[rdi]. The native incoming address is scalar. The new lowering selects the unchanged scalar recovery arm directly for unanimous incoming scalar types. Read width, helper, zero-on-fault behavior and destination write stay faithful to P. Other incoming types retain the normal memory arm.

Validation: ten focused tests pass. The extracted scalar recovery body matches the predecessor exactly. Native context evidence confirms selection at P0x2a55 and P0x2a58.
Counts before -> after on landed source: named Tracee cohort 0/1 -> {int(state['landed'])}/1; recorded x86 census 299/385 -> {299+int(state['landed'])}/385. Other application counts are unchanged; no census was run.
Outcome: {state['outcome']}. Verdict: {state['verdict'] or 'none'}.
Rounded frame chain: {state.get('frame', {}).get('rounded_chain', 'not measured')} bytes. Production landed: {state['landed']}. Error: {state['error'] or 'none'}.
Checker summary: {(R / 'summary.log').read_text() if (R / 'summary.log').exists() else 'none'}
Exact next step: {next_step}
Blockers: {state['error'] or ('none' if state['landed'] else 'no landed acceptance gain')}.
Background: pipeline finished; no task job remains. Raw evidence: {R}.
"""
(R / 'result.md').write_text(result)
(C / 'cx' / TASK / 'result.md').write_text(result)
d = M / 'kprog/results/verify-tasks' / TASK
d.mkdir(parents=True, exist_ok=True)
for name in ['README.md', 'result.md']:
    (d / name).write_text(result)
for name in ['pipeline.py', 'pipeline-status.json', 'source-tests.log', 'context.json', 'btf-evidence.json', 'render-source.json', 'mapped-source.json', 'native-scalar-contexts.json', 'scalar-body-identity.json',
             'verification-source-identity.json', 'frames.log', 'bsame.log',
             'claim.log', 'lookup.log', 'index-add.log', 'summary.log',
             'generate.exit', 'load.exit', 'pipeline-error.log', 'land.log',
             'drop.log', 'drop-error.log', 'instruction-evidence.json']:
    p = R / name
    if p.is_file():
        shutil.copyfile(p, d / name)
if (B.parent / 'gen.json').is_file():
    shutil.copyfile(B.parent / 'gen.json', d / 'gen.json')
if (R / 'verdicts' / (KEY + '.json')).is_file():
    shutil.copyfile(R / 'verdicts' / (KEY + '.json'), d / (KEY + '.json'))
message = R / 'receipt-final-message.txt'
message.write_text('Record proven scalar recovery lowering and Tracee checker outcome\n')
rc = run(['bash', C / 'csub/commit.sh', TASK, message,
          *[str(p.relative_to(M)) for p in sorted(d.iterdir()) if p.is_file()]],
         'receipt-final')
(R / 'finish.exit').write_text(str(rc) + '\n')
