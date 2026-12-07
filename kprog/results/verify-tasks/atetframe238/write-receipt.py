from pathlib import Path
import json,shutil,subprocess,fcntl,sys,os
R=Path('/workspaces/kprog-raw/atetframe238');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe238')
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 D.mkdir(parents=True,exist_ok=True)
 def read(name,default=None):
  p=R/name
  return json.loads(p.read_text()) if p.exists() else default
 state=read('pipeline-state.json',{'state':'generation'})
 complete=read('complete.json',{})
 frame=read('frame-evidence.json',{})
 source=(R/'source-commit.txt').read_text().strip()
 accepted=bool(complete.get('accepted') and complete.get('worktree')=='land')
 after='1/1' if accepted else '0/1'
 pids={n:(R/(n+'.pid')).read_text().strip() for n in ['driver','pipeline'] if (R/(n+'.pid')).exists()}
 next_step=(
  'Inspect complete.json, frame-evidence.json, latest-bsame.txt and load-results.json. The completion driver measures B, compares retained objects, reserves and loads only eligible changed B once, then lands a named gain or saves and drops the worktree. '
  'If it reports frame-exceeds-512, continue with a region cut or shorter saved-stack-value lifetimes at machine block 4453 (.loopexit962060), using live-frame-evidence.json; another coordinate change or a coloring-only change has no measured gain here.'
 )
 if complete:
  next_step=('Retain the landed named acceptance; coordinator census supplies full totals.' if accepted else
   'Restore 6561d7ce95 in a fresh wt.sh worktree. Read frame-evidence.json and latest-bsame.txt once. Partition the live SSA interface at machine block 4453 (.loopexit962060), or shorten saved-stack-value lifetimes before allocation; keep one helper in .text and a rounded call chain of at most 512 B. Generate post-BZEDvA only, compare with retained B, claim and load an eligible changed B once. The shifted-expression pass alone has no measured packing gain on the predecessor MIR.')
 text=f'''atetframe238: reduce private storage before another stack-write coordinate change.

Production candidates (saved unless completion names a landed change):
31ca4d0a4e Restore measured stack-write candidate for storage reduction
6561d7ce95 Reconstruct shifted private spills from stable stored operands
Design basis: kprog/docs/design.md compilation step 2 specializes the faithful ISA interpreter to P and compiles B before ordinary static checking. No post-verification transformation is added.

Predecessor 51f7849219 completed at 592 B, 256779 instructions, 19 default objects and 52 spill objects. It was saved and dropped without a claim or load. The retained e15887d196 B remains refused at 16777217 processed instructions; first refusal B231568/P0x598. Its frame is 504 B with 41 spills. These records remain with their respective B.

The new candidate reconstructs a shifted private spill from a stable stored operand with the original ordered operations. Reloads require an identical reaching expression on every incoming path; independent stored lifetimes may use different expressions. Observable roots, missing definitions and changed roots retain storage. All 66 focused tests pass. The predecessor's before/ordered MIR each yields zero reconstructed slots with this pass.

Backward direct-frame liveness reports a 536 B live set across 67 packable objects at machine block 4453 (.loopexit962060); excluded objects account for another 56 B. This is the existing packer's conservative CFG estimate, not a proof of minimum frame size. live-frame-evidence.json retains the block instructions and debug locations. The estimate motivates reducing the live interface rather than another coloring-only change.

Source: {source}. State: {state.get('state')}. Completion: {json.dumps(complete,sort_keys=True)}.
Candidate frame: {-frame['deepest_direct_access'] if frame else 'pending'} B. Instructions: {frame.get('instructions','pending')}.
Generation uses this worktree's kprog/verify/gen.py under a 6 GiB process limit. Guest loads, if eligible, use 16 GiB outside that limit. B is compared with both retained e15887d196 and the latest 51f7849219 object before an indexed first load. A frame above 512 B gets no claim or load.

Named counts before -> after: Tetragon 0/1 -> {after}; BCC, Cilium, Katran, OTel and Tracee 0/0 -> 0/0 each. Full application totals belong to the coordinator census.
Background PIDs: {json.dumps(pids)}. Raw output: {R}. Generation expected 2-10 minutes after launch; eligible Spark result 5-15 minutes after transfer. The driver finalizes the receipt and removes its worktree on completion.
Exact next step: {next_step}
Blockers: {'none' if accepted else 'predecessor frame exceeds 512 B; candidate measurement pending' if not frame else 'candidate frame exceeds 512 B' if frame['deepest_direct_access'] < -512 else 'see per-B verdict and pipeline state'}.
'''
 (R/'result.md').write_text(text);(C/'cx/atetframe238/result.md').write_text(text)
 (D/'README.md').write_text(text);(D/'result.md').write_text(text)
 (D/'counts.tsv').write_text('app\tbefore\tafter\nscope-tetragon\t0/1\t'+after+'\n')
 files=['source-commit.txt','restored-paths.json','focused-tests.log','shifted-tests.log','production-message.txt','restore-message.txt','probe.json','probe-before.json','live-frame-evidence.json','liveness.py','generate.sh','capture_gen.py','requests.tsv','frame.py','pipeline.py','write-receipt.py','pipeline-state.json','frame-evidence.json','frame-delta.json','preload-bsame.txt','latest-bsame.txt','candidate-comparisons.json','candidate-frame-measurements.json','load-results.json','complete.json','worktree-finish.log','pipeline.error']
 paths=[str((D/name).relative_to('/workspaces/repository')) for name in ['README.md','result.md','counts.tsv']]
 for name in files:
  if (R/name).exists():
   shutil.copyfile(R/name,D/name);paths.append(str((D/name).relative_to('/workspaces/repository')))
 msg=R/'receipt-message.txt';msg.write_text('Record shifted-storage candidate and post-BZEDvA frame evidence\n')
 p=subprocess.run([str(C/'csub/commit.sh'),'atetframe238',str(msg),*paths],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 (R/('completion-receipt.log' if complete else 'receipt-commit.log')).write_text(p.stdout)
 if p.returncode:print(p.stdout[-2000:]);raise SystemExit(p.returncode)
 print(p.stdout.splitlines()[-1] if p.stdout.splitlines() else 'receipt committed')
