from pathlib import Path
import fcntl,json,subprocess,shutil,datetime
R=Path('/workspaces/kprog-raw/atetframe269');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 state=json.loads((R/'complete.json').read_text());source=(R/'source-commit.txt').read_text().strip()
 loads=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 frame=json.loads((R/'frame-evidence.json').read_text()) if (R/'frame-evidence.json').exists() else {}
 accepted=state['state']=='landed' and state['accepted']
 pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
 comparison=json.loads((R/'candidate-comparisons.json').read_text()) if (R/'candidate-comparisons.json').exists() else []
 summaries=''.join(p.read_text() for p in R.glob('*.vlog.txt')).strip() or 'New B verdict pending.'
 if accepted:nextstep='Include the landed named acceptance in the next census. No regeneration or reload.'
 elif loads:nextstep='Preserve the indexed verdict; map the first refusal in post-BZEDvA.context.vlog.txt using the new BTF and native proof, then specialize the measured value form with native semantics retained and frame <=512 B. Do not claim or load this B again.'
 else:nextstep='Read complete.json after completion exits. The existing completion job finishes generation, measures the frame, compares with bsame, claims once, dispatches only a reserved first load, collects and indexes, and lands on acceptance or saves and drops on refusal. If collection is pending, collect the existing dispatched load with collect.py under its existing claim; never redispatch it.'
 text=f'''atetframe269: static-trip-count fixed stack release.

Commits:
dfe206331a — Retain constant-address stack release candidate dependencies (13 files, +2863/-336; restored saved source and focused tests).
24575c9c05 — Use constant arena coordinates for helper stack release (3 files, +32/-17; restored predecessor candidate).
f5a595fd46 — Use a static trip count for fixed stack release (2 files, +6/-5; production macro and freeze evidence).
Generated source commit: {source}. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to target native code.

Prior B at 335e4e7ba1: refused at B16040 / P0x1978 (add sp, sp, #0x50), processed 16,777,217, frame 456 B. Its retained tail has release cursor values 113,114,115 and arena offsets 241,242,243. BTF maps the instruction to line 19225, after the map lookup and paired restores. The prior verdict was summarized once and received no new claim or load. Evidence: instruction-evidence.json and prior-refusal-tail.txt.
The fixed release now predicates each byte inside a static-trip-count loop instead of a data-dependent exit. Clipped endpoints, independent ascending environment reads, signed wrap and intersecting scalar tags are preserved. Both executable boundary tests pass.

State: {state['state']}. Error: {state.get('error') or 'none'}.
Candidate direct frame: {abs(frame.get('deepest_direct_access',0)) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}.
Comparison: {json.dumps(comparison)}.
New load summaries: {summaries}
Named application counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts remain with the coordinator census. Verification commit comes from candidate-comparisons.json; before generation it is c65d03ba6587a59916d4e33853e8757c12664b10.

Exact next step: {nextstep}
Background PIDs: {pids}. Outputs: {R}. Generation started 05:04Z, expected by 05:14Z. A reserved first Spark load is expected within 5-15 minutes after relay dispatch. Completion deadline is 35 minutes from its start; task worktree created 05:02Z, removed on landing or saving and dropping. Generation alone is limited to 6 GiB; the Spark guest has 16 GiB. Pod address 10.42.1.20, HTTP port 57269, relay request atetframe269-1.sh. No performance run.
Blockers: {state.get('error') or ('none' if accepted else 'named request has no landed acceptance')}.
'''
 dest=M/'kprog/results/verify-tasks/atetframe269';dest.mkdir(parents=True,exist_ok=True)
 for p in [dest/'README.md',dest/'result.md',R/'result.md',C/'cx/atetframe269/result.md']:p.write_text(text)
 for name in ['source-commit.txt','focused-tests.log','instruction-evidence.json','prior-refusal-tail.txt','native-region.txt','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','complete.json','load-results.json','generate.sh','prepare-candidate.py','load.py','load-server.py','collect.py','completion.py','report.py']:
  if (R/name).exists():shutil.copyfile(R/name,dest/name)
 for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
 for p in (R/'results').glob('*/*'):
  if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
 msg=R/'receipt-message.txt';msg.write_text('Record fixed release cursor evidence and static trip count candidate\n')
 with (R/'receipt-commit.log').open('a') as log:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe269',str(msg),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
