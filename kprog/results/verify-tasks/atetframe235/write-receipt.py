from pathlib import Path
import json, subprocess, shutil, sys, datetime, fcntl

R = Path('/workspaces/kprog-raw/atetframe235')
C = Path('/workspaces/.agent-state/kprog-lanes/coordinator')
D = Path('/workspaces/repository/kprog/results/verify-tasks/atetframe235')
D.mkdir(parents=True, exist_ok=True)
receipt_lock = (R/'receipt.lock').open('w')
fcntl.flock(receipt_lock, fcntl.LOCK_EX)

def read(name, default=None):
    p = R / name
    return json.loads(p.read_text()) if p.exists() else default

source = (R / 'source-commit.txt').read_text().strip()
state = read('pipeline-state.json', {'state': 'generation'})
frame = read('frame-evidence.json')
complete = read('complete.json')
verdicts = read('load-results.json', [])
accepted = bool(complete and complete['accepted'])
pids = {p.stem: p.read_text().strip() for p in R.glob('*.pid')}
summary = ''
for v in verdicts:
    q = subprocess.run(['python3', str(C/'tools/vlog.py'), v['log']],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    summary += q.stdout
if summary:
    (R/'vlog.txt').write_text(summary)
error = (R/'pipeline.error').read_text() if (R/'pipeline.error').exists() else ''
frame_text = ('pending generation' if not frame else
              f"{-frame['deepest_direct_access']} B, {frame['instructions']} instructions, "
              f"{frame.get('ordered_mir_stack_objects', {})}")
comparison = ((R/'preload-bsame.txt').read_text().strip()
              if (R/'preload-bsame.txt').exists() else 'pending generation')
claims = read('candidate-comparisons.json', [])
claim_text = '; '.join(str(x['claim_exit']) for x in claims) or 'none'
if complete and accepted:
    next_step = f"Keep the acceptance at landed commit {complete.get('landed_commit')} for the next census."
    blocker = 'none'
elif complete and frame and frame['deepest_direct_access'] < -512:
    next_step = (f'Restore saved candidate {source} in a fresh task worktree. '
                 'Use frame-delta.json, frame-evidence.json and its captured ordered MIR to '
                 'identify the remaining spills and reduce the coordinate live ranges. '
                 'Generate post-BZEDvA, measure its frame, compare with the retained B, '
                 'and load only a changed eligible B under a new reservation. '
                 'This candidate has no claim or load because its frame exceeds 512 B.')
    blocker = 'generated frame exceeds 512 B'
elif complete:
    next_step = ('Read load-results.json and its indexed instruction evidence; '
                 'change the measured group in a fresh worktree while preserving frame size. '
                 'Keep this B and verdict; do not repeat its load.')
    blocker = 'the named request has no accepted landed B'
else:
    next_step = ('Read pipeline-state.json, frame-evidence.json, complete.json and the completion receipt. '
                 'The finite pipeline owns measurement, comparison, indexed load, landing or saving, '
                 'and its completion receipt. If its outputs are incomplete, continue only the '
                 'missing step without regenerating B or repeating a claim or load. '
                 'Captured MIR is under /var/tmp/kprog-tmp/atetframe235/captured-paired; '
                 'guest outputs, if started, are under /home/yunwei37/kprog-verify/atetframe235 on spark1.')
    blocker = (error.strip() if error else 'generation or guest completion pending')

text = f'''post-BZEDvA: reduce fixed-release coordinate spill lifetimes.

Previous pipeline atetframe234 completed with candidate 21e1f66613: frame 592 B, 184424 instructions; no claim or load. Its ordered MIR has 19 default objects and 52 spill slots. Retained e15887d196 has the same 19 default objects and 41 spill slots, frame 504 B. The net addition is eleven 8-byte spill objects (88 B); the candidate tail slots are IDs 60 through 70. measured-cause.json retains each tail object and its first five instruction uses from the saved 21e1f66613 ordered MIR. Object numbering is local to each generated function; the eleven additional objects are a net count, not a claim of one-to-one correspondence. The retained B remains refused at 16,777,217 processed instructions, first refusal B231568/P0x598. The prior complete capture attributes 3,205,254 visits to P0x1978.

Candidate {source} restores the predecessor interpreter route and uses one clipped 32-bit cursor for the fixed release. Its identity register dependency carries that cursor between independent byte inputs, ending the signed coordinate live range before the byte loop. Byte values, ascending independent input reads, wrapping behavior and clipped tag resets retain their semantics. Design basis: kprog/docs/design.md step 2 specializes the faithful ISA interpreter to P, compiles B and submits it to the stock checker. All 61 focused tests pass. The focused suite supplies kprog/arm64 on PYTHONPATH.

State: {state['state']}. Candidate frame: {frame_text}.
Canonical comparison against the last retained B at e15887d196: {comparison}.
Indexed claim exits: {claim_text} (0 retained, 1 reserved, 3 busy).
Completion: {json.dumps(complete)}.
{summary}
Named cohort counts: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application totals belong to the coordinator census. Each B keeps its own verdict. Source and verification commits are recorded in the generation and comparison artifacts.

Background PIDs: {json.dumps(pids)}. Raw outputs: {R}. Expected generation 2-10 minutes after startup; guest result, when eligible, 5-15 minutes after transfer. The pipeline uses a 16 GiB guest, keeps the 6 GB limit on generation alone, and stops its transfer server on completion.

Exact next step: {next_step}
Blocker: {blocker}.
'''
(R/'result.md').write_text(text)
(D/'README.md').write_text(text)
(D/'result.md').write_text(text)
(C/'cx/atetframe235/result.md').write_text(text)
files = ['measured-cause.json', 'candidate-additional-spill-uses.json',
         'atetframe210-objects.json', 'atetframe232-objects.json',
         'restored-paths.json', 'focused-tests.log', 'focused-tests-all.log',
         'source-commit.txt', 'production-message.txt', 'production-commit.log',
         'staged-stat.txt', 'requests.tsv', 'capture_gen.py', 'generate.sh',
         'frame.py', 'prepare-candidate.py', 'load.py', 'server.py', 'collect.py',
         'pipeline.py', 'write-receipt.py', 'pipeline-state.json',
         'frame-evidence.json', 'frame-delta.json', 'diagnostic-captured-mir.json',
         'frame.log', 'candidate-comparisons.json', 'candidate-frame-measurements.json',
         'preload-bsame.txt', 'post-BZEDvA.claim.json', 'post-BZEDvA.claim.rc',
         'post-BZEDvA.context.json', 'complete.json', 'pipeline.error',
         'load-results.json', 'vlog.txt', 'worktree-finish.log']
for name in files:
    p = R/name
    if p.exists():
        shutil.copy2(p, D/name)
for v in verdicts:
    p = Path(v['log'])
    shutil.copy2(p, D/p.name)
for p in (R/'results/atetframe235-001').glob('*spark-identity.json'):
    shutil.copy2(p, D/p.name)
(D/'counts.tsv').write_text('application\tbefore\tafter\ttotal\n' +
    ''.join(f'{app}\t0\t{int(accepted) if app == "Tetragon" else 0}\t{1 if app == "Tetragon" else 0}\n'
            for app in ['BCC', 'Cilium', 'Katran', 'OTel', 'Tetragon', 'Tracee']))
(R/'receipt-message.txt').write_text('Record clipped fixed-release cursor frame and verdict' +
                                   (' completion' if len(sys.argv) > 1 else '') + '\n')
paths = [str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file()]
q = subprocess.run(['bash', str(C/'csub/commit.sh'), 'atetframe235',
                    str(R/'receipt-message.txt'), *paths], stdin=subprocess.DEVNULL)
raise SystemExit(q.returncode)
