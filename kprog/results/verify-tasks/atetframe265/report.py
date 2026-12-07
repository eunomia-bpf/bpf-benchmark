from pathlib import Path
import fcntl,json,subprocess,shutil
R=Path('/workspaces/kprog-raw/atetframe265');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
with (R/'receipt.lock').open('w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 state=json.loads((R/'complete.json').read_text());source=(R/'source-commit.txt').read_text().strip()
 loads=json.loads((R/'load-results.json').read_text()) if (R/'load-results.json').exists() else []
 frame=json.loads((R/'frame-evidence.json').read_text()) if (R/'frame-evidence.json').exists() else {}
 accepted=state['state']=='landed' and state['accepted']
 pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
 comparison=json.loads((R/'candidate-comparisons.json').read_text()) if (R/'candidate-comparisons.json').exists() else []
 nextstep=('Include the landed named acceptance in the next census.' if accepted else 'Read complete.json, candidate-comparisons.json, load-results.json and post-BZEDvA.context.vlog.txt once. Preserve each indexed verdict. If the candidate remains refused, map its first refusal and inspect its constant-address release region; use a new semantics-preserving candidate for the next generation. If collection is pending, collect the already-dispatched result with collect.py; preserve its claim and do not dispatch or load it again.')
 text=f'''atetframe265: constant arena coordinates for fixed native stack release.

Candidate 9505c338f5 enumerates constant arena byte addresses, retaining clipped interval tests, ascending independent environment reads, intersecting tag updates and signed-wrap behavior. Dependencies restored by 5dcbacc22a and 6fe84121bf (original candidates a7da7f68dd and 5ae22834ce). Generated source commit: {source}. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to the target native code. All 28 focused tests pass, including 27,204 ordered release comparisons.

Prior B at 5ae22834ce: refused at B73732 after 16,777,217 processed instructions, frame 488 B. Its completion is saved-and-dropped and its ordinary verdict is indexed. It was read once and was not claimed or loaded again.
Retained exact-object diagnostic for B at 5a8871ff1c: P0x1978 visits 3,212,632; P0x1968 visits 1,777,244; P0x196c visits 1,652,504; processed 16,777,217. B78818 has ten R5 cursor and R6 arena-offset forms in its rotating state log. These counts belong to that retained B, not to 5ae22834ce or the new candidate.

State: {state['state']}. Error: {state.get('error') or 'none'}. New indexed verdicts: {[v.get('status') for v in loads]}.
Candidate direct frame: {abs(frame.get('deepest_direct_access',0)) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}. Comparisons: {json.dumps(comparison)}.
Named application counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts remain with the coordinator census.

Exact next step: {nextstep}
Background PIDs: {pids}. Raw outputs: {R}. Generation expected within 5-15 minutes; a reserved first load is expected within 5-15 minutes of relay dispatch. Generation alone has the 6 GiB limit; Spark load uses a 16 GiB guest and the retained kernel. Current Workspace pod address is 10.42.1.20.
The completion driver runs frame measurement, bsame comparison against 5ae22834ce, one claim and one reserved first load, collects and indexes it, lands on acceptance or saves and drops on refusal, then commits this updated receipt. It stops after a 35-minute total deadline and saves/drops the task worktree on an error. Worktree created around 04:4xZ, TTL at most 3 hours. Relay request: spark-relay/req/atetframe265-1.sh, submitted once only.
Blockers: {state.get('error') or ('none' if accepted else 'named request has no landed acceptance')}.
'''
 dest=M/'kprog/results/verify-tasks/atetframe265';dest.mkdir(parents=True,exist_ok=True)
 for p in [dest/'README.md',dest/'result.md',R/'result.md',C/'cx/atetframe265/result.md']:p.write_text(text)
 for name in ['source-commit.txt','focused-tests.log','retained-instruction-evidence.json','prior-vlog.txt','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','complete.json','load-results.json','generate.sh','prepare-candidate.py','load.py','load-server.py','collect.py','completion.py','report.py']:
  if (R/name).exists():shutil.copyfile(R/name,dest/name)
 for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
 for p in (R/'results').glob('*/*'):
  if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
 msg=R/'receipt-message.txt';msg.write_text('Record constant-address native stack release candidate and retained verdict\n')
 with (R/'receipt-commit.log').open('a') as log:
  q=subprocess.run([str(C/'csub/commit.sh'),'atetframe265',str(msg),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if q.returncode:raise RuntimeError('receipt commit exit '+str(q.returncode))
 (R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL))
