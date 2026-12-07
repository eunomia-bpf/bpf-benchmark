from pathlib import Path
import fcntl,json,subprocess,shutil
R=Path('/workspaces/kprog-raw/atetframe270');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 state=json.loads((R/'complete.json').read_text());source=(R/'source-commit.txt').read_text().strip()
 loads=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 frame=json.loads((R/'frame-evidence.json').read_text()) if (R/'frame-evidence.json').exists() else {}
 accepted=state['state']=='landed' and state['accepted']
 pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
 comparisons=json.loads((R/'candidate-comparisons.json').read_text()) if (R/'candidate-comparisons.json').exists() else []
 summaries=''.join(p.read_text() for p in R.glob('*.vlog.txt')).strip() or 'New B verdict pending.'
 if accepted:nextstep='Include the landed named acceptance in the next census. No regeneration or reload.'
 elif loads:nextstep='Preserve the indexed verdict. Map the first refusal in post-BZEDvA.context.vlog.txt through the new BTF and native proof, then change the measured value form with native semantics retained and frame <=512 B. Do not claim or load this B again.'
 elif state.get('error'):nextstep='Read completion-error.txt and complete.json; finish only the missing step. A dispatched load stays under its existing claim; collect its output rather than redispatching. Saved candidate commits are 3e656c498a and 14e30a9f47.'
 else:nextstep='Read complete.json once after completion exits. The existing job finishes generation, measures the frame, compares with bsame, claims once, dispatches only a reserved first load, collects and indexes, and lands on acceptance or saves and drops on refusal. If a load is already dispatched, collect it under its existing claim without redispatching.'
 text=f'''atetframe270: fixed stack release from the clipped lower bound.

Commits:
3e656c498a — Retain fixed stack release candidate dependencies (13 files, +2868/-333; restore saved dependencies and tests while retaining the current map-pointer observation).
14e30a9f47 — Start fixed stack release at its clipped lower bound (2 files, +8/-7; production macro and freeze evidence).
Generated source commit: {source}. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to the target native code.

Prior B at f5a595fd46: refused at B15726 / P0x1978 (add sp, sp, #0x50), processed 16,777,217, frame 464 B. BTF maps B15726 to source line 19225. The retained tail has clipped bounds 80 and 160; the cursor traverses 0 through 23 before it can issue an environment read. Evidence: prior-instruction-evidence.json and prior-value-forms.json. The prior verdict received no new claim or load.
The fixed release now enumerates at most COUNT bytes beginning at the clipped lower bound. Clipped endpoints, independent ascending environment reads, signed wrap and intersecting scalar tags are preserved. Both executable release boundary tests pass. The 27 restored frame-storage tests pass when invoked from their module directory; the earlier root invocation's two import errors remain in dependency-tests.log.

State: {state['state']}. Error: {state.get('error') or 'none'}.
Candidate direct frame: {abs(frame.get('deepest_direct_access',0)) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}.
Comparison: {json.dumps(comparisons)}.
New load summaries: {summaries}
Named application counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Pending work adds no verdict. Full application counts remain with the coordinator census. Verification commit is recorded in candidate-comparisons.json when generation finishes.

Exact next step: {nextstep}
Background PIDs: {pids}. Outputs: {R}. Generation started {(R/'started-at.txt').read_text().strip()}, expected within 10 minutes. A reserved first Spark load is expected within 5-15 minutes after relay dispatch. Completion deadline is 35 minutes from its start. Task worktree is removed on landing or saving and dropping. Generation alone is limited to 6 GiB; the Spark guest has 16 GiB. Pod address 10.42.1.20, HTTP port 57270, relay request atetframe270-1.sh. No performance run.
Blockers: {state.get('error') or ('none' if accepted else 'named request has no landed acceptance')}.
'''
 dest=M/'kprog/results/verify-tasks/atetframe270';dest.mkdir(parents=True,exist_ok=True)
 for p in [dest/'README.md',dest/'result.md',R/'result.md',C/'cx/atetframe270/result.md']:p.write_text(text)
 names=['source-commit.txt','focused-tests.log','dependency-tests.log','dependency-tests-corrected.log','prior-instruction-evidence.json','prior-value-forms.json','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','complete.json','load-results.json','generate.sh','prepare-candidate.py','load.py','load-server.py','collect.py','completion.py','report.py','frame.py','dependency-commit.log','candidate-commit.log']
 for n in names:
  if (R/n).exists():shutil.copyfile(R/n,dest/n)
 for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
 for p in (R/'results').glob('*/*'):
  if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
 msg=R/'receipt-message.txt';msg.write_text('Record clipped stack release cursor evidence and candidate status\n')
 with (R/'receipt-commit.log').open('a') as log:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe270',str(msg),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
