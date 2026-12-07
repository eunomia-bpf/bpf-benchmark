from pathlib import Path
import json, subprocess, shutil, fcntl

R=Path('/workspaces/kprog-raw/atetframe237')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe237')
D.mkdir(parents=True,exist_ok=True)
lock=(R/'receipt.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
def read(name,default=None):
    p=R/name
    return json.loads(p.read_text()) if p.exists() else default
source=(R/'source-commit.txt').read_text().strip()
state=read('pipeline-state.json',{'state':'generation'})
frame=read('frame-evidence.json')
complete=read('complete.json')
verdicts=read('load-results.json',[])
accepted=bool(complete and complete['accepted'])
summary=''
for v in verdicts:
    p=subprocess.run(['python3',str(C/'tools/vlog.py'),v['log']],stdin=subprocess.DEVNULL,capture_output=True,text=True)
    summary+=p.stdout
if summary:(R/'vlog.txt').write_text(summary)
comparison=(R/'preload-bsame.txt').read_text().strip() if (R/'preload-bsame.txt').exists() else 'pending generation'
claims=read('candidate-comparisons.json',[])
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
error=(R/'pipeline.error').read_text() if (R/'pipeline.error').exists() else ''
if accepted:
    next_step=f"Keep the indexed acceptance at landed commit {complete.get('landed_commit')} for the census."
    blocker='none'
elif complete and frame and frame['deepest_direct_access'] < -512:
    next_step=f'Restore saved candidate {source} in a fresh task worktree. Compare its captured ordered MIR with bc1b0f5061 using measured-cause.json and frame-evidence.json; reduce the remaining stack-store coordinate and alignment-mask lifetimes. Generate only post-BZEDvA, measure the frame, compare with bsame.py, and reserve and load only an eligible changed B once.'
    blocker='generated frame exceeds 512 B'
elif complete:
    next_step='Read load-results.json and vlog.txt; use the first refusal instruction and its source mapping to select the next frame-neutral change. Keep this indexed B verdict without another claim or load.'
    blocker='named request has no accepted landed B'
else:
    next_step='Read pipeline-state.json, frame-evidence.json, preload-bsame.txt, complete.json and pipeline.error. The detached finite pipeline owns frame measurement, comparison, eligible indexed first load, landing or saving, and completion receipt. Continue only a missing step; do not regenerate an existing B or repeat a claim or load. Captured MIR: /var/tmp/kprog-tmp/atetframe237/captured-paired. Spark first-load output, if started: /home/yunwei37/kprog-verify/atetframe237 on spark1.'
    blocker=error.strip() or 'generation or first guest result pending'
frame_text='pending' if not frame else f"{-frame['deepest_direct_access']} B; {frame['instructions']} instructions; {frame.get('ordered_mir_stack_objects',{})}"
text=f'''post-BZEDvA: share the observed stack-write coordinate with tag storage.

Predecessor bc1b0f5061 completed with a 592 B frame, 216497 instructions, 19 default objects and 52 spill objects. No claim or load occurred. The retained e15887d196 B has a 504 B frame, 19 default objects and 41 spill objects, and remains refused at 16777217 processed instructions, first refusal B231568/P0x598. The earlier full capture records 3205254 visits at P0x1978.

The net increase is eleven 8-byte objects. Object numbers are local and are not consecutive: the predecessor's prior description of IDs 60 through 70 was incomplete. Candidate-only IDs versus the baseline are 30,46,55,56,57,58,60,61,62,63,68,69,98,105,111,176,200; baseline-only IDs are 48,51,84,92,95,146. These set differences do not establish one-to-one semantic correspondence. measured-cause.json retains first-use instruction contexts. Slots 98 and 176 save alignment masks; slots 111 and 200 save a byte coordinate and its word index at generated source line 5232 (paired stack store).

Candidate {source} restores the saved clipped-release interpreter route and places the identity index observation before the byte/tag coordinate alias. The byte and tag stores share one observed coordinate instead of retaining pre-observation and post-observation values. Numerical indexes, value bytes, tag semantics and the observation remain. Design basis: kprog/docs/design.md step 2 specializes the faithful ISA interpreter to P, compiles B and submits it to the stock checker. All 61 focused tests pass; the release test exhausts clipped interval pairs, immediate counts and signed endpoint wrap.

State: {state['state']}. Frame: {frame_text}.
Comparison against retained e15887d196 B: {comparison}.
Claim exits: {[x.get('claim_exit') for x in claims]} (0 retained, 1 reserved, 3 busy).
Completion: {json.dumps(complete)}.
{summary}
Named application counts: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application totals belong to the census. Each B retains its own verdict. Generation metadata records source and verification commits.

Background PIDs: {json.dumps(pids)}. Raw outputs: {R}. Expected generation: 2-10 minutes after launch; an eligible Spark guest result: 5-15 minutes after transfer. Generation alone has a 6 GB address-space limit. The guest uses 16 GiB. Current pod address: {(R/'pod-address.txt').read_text().strip()}. The pipeline stops its transfer server on completion.

Exact next step: {next_step}
Blocker: {blocker}.
'''
(R/'result.md').write_text(text)
for p in [D/'README.md',D/'result.md',C/'cx/atetframe237/result.md']:p.write_text(text)
for p in R.iterdir():
    if p.is_file() and p.suffix in {'.py','.sh','.json','.tsv','.txt'} and p.name not in {'receipt-message.txt'}:
        shutil.copy2(p,D/p.name)
for name in ['focused-tests.log','focused-tests-all.log','production-commit.log','frame.log','worktree-finish.log']:
    if (R/name).exists():shutil.copy2(R/name,D/name)
for v in verdicts:shutil.copy2(v['log'],D/Path(v['log']).name)
for p in (R/'results/atetframe237-001').glob('*spark-identity.json'):shutil.copy2(p,D/p.name)
(D/'counts.tsv').write_text('application\tbefore\tafter\ttotal\n'+''.join(f'{app}\t0\t{int(accepted) if app=="Tetragon" else 0}\t{1 if app=="Tetragon" else 0}\n' for app in ['BCC','Cilium','Katran','OTel','Tetragon','Tracee']))
(R/'receipt-message.txt').write_text('Record shared stack-write coordinate frame and verdict state\n')
paths=[str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file()]
q=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe237',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL)
raise SystemExit(q.returncode)
