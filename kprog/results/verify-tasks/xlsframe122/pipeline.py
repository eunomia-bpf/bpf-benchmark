from pathlib import Path
import datetime, hashlib, json, os, shutil, subprocess, traceback

TASK = 'xlsframe122'
R = Path('/workspaces/kprog-raw') / TASK
W = Path('/var/tmp/kprog-worktrees') / ('kprog-' + TASK)
M = Path('/workspaces/repository')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
T = C / 'tools'
KEY = 'x86_kvm_corpus_20261201_143829_608812-post-LSEu4v'
REQ = '/workspaces/kprog-raw/xlsframe72/requests.tsv'
B = R / 'gen' / KEY / 'trusted_x86.bpf.o'
OLD = Path('/workspaces/kprog-raw/xlsframe119/gen') / KEY / B.name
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
                + REQ + ' ' + str(R / 'gen') + ' /var/tmp/kprog-tmp/xlsframe122/generation 1'],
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
    shutil.rmtree('/var/tmp/kprog-tmp/xlsframe122')
except Exception as exc:
    state['error'] = str(exc)
    state['outcome'] = 'pipeline stopped'
    (R / 'pipeline-error.log').write_text(traceback.format_exc())
    if W.exists():
        run(['bash', C / 'wt.sh', 'drop', TASK], 'drop-error')

state['background_pid'] = None
persist()
next_step = ('Continue the census on landed source.' if state['landed'] else
             'Read pipeline-status.json, summary.log and the first-load verdict. '
             'If refused, map the first refusal to generated source and address that measured instruction. '
             'If no B was produced or loaded, correct the recorded failure and resume that unfinished step. '
             'Do not regenerate or reload an indexed B.')
text = f"""Tracee post-LSEu4v scalar copy-result merge

Candidate {source}: continue b936e3aadf on current master; initialize the packed copy result to zero and keep it live before the handled test. Native byte-copy values, memory accesses and fallback behavior stay equivalent.
Retained cause: B at b936e3aadf skipped the copy on the unhandled edge, then reloaded private handled storage. The checker allowed that flag to be one; the undefined result used R8's event_data_map pointer at B486613. Every return inside x86_sim_bpf_copy_bytes is a packed scalar or zero. The missing definition is the caller's unhandled edge.
Focused validation: 15 source tests passed, including ordered byte-copy values, zero/fault/overlap cases, request intervals and fixed stack lowering.

Counts: named Tracee cohort before 0/1 accepted; after on landed source {int(state['landed'])}/1. Recorded x86 census baseline 299/385; whole-application counts belong to the census.
Outcome: {state['outcome']}. Verdict: {state['verdict'] or 'none'}. Frame: {state.get('frame', 'none')}.
Production landed: {state['landed']}. Error: {state['error'] or 'none'}.
Checker summary: {(R / 'summary.log').read_text() if (R / 'summary.log').exists() else 'none'}
Exact next step: {next_step}
Blockers: {state['error'] or ('none' if state['landed'] else 'no landed acceptance gain')}.
Background: pipeline finished; no task job remains. Raw evidence: {R}.
"""
(R / 'result.md').write_text(text)
(C / 'cx' / TASK / 'result.md').write_text(text)
d = M / 'kprog/results/verify-tasks' / TASK
d.mkdir(parents=True, exist_ok=True)
for name in ['README.md', 'result.md']:
    (d / name).write_text(text)
for name in ['pipeline.py', 'pipeline-status.json', 'source-tests.log', 'context.json',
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
message.write_text('Record scalar copy-result merge lowering and Tracee checker outcome\n')
rc = run(['bash', C / 'csub/commit.sh', TASK, message,
          *[str(p.relative_to(M)) for p in sorted(d.iterdir()) if p.is_file()]],
         'receipt-final')
(R / 'finish.exit').write_text(str(rc) + '\n')
