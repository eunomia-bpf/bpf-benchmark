from pathlib import Path
import json, subprocess, shutil, fcntl
R=Path('/workspaces/kprog-raw/atetframe261');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
lock=(R/'receipt.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
def read(n,default=None):
 p=R/n;return json.loads(p.read_text()) if p.exists() else default
state=read('complete.json',dict(state='relay-request-queued',accepted=False,error=None))
source=(R/'source-commit.txt').read_text().strip();frame=read('frame-evidence.json',{});loads=read('load-results.json',[]);counts=read('exact-object-counts.json',{})
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
accepted=state.get('accepted',False) and state['state']=='landed'
nextstep=('Include the landed named acceptance in the next census.' if accepted else 'Read complete.json, load-results.json and post-BZEDvA.context.vlog.txt once after completion. A refused changed B keeps its indexed verdict. Use its first refusal instruction and the retained exact-object evidence to specialize the leading release value to one form while preserving ordered independent reads, tags and native stack semantics; generate only post-BZEDvA, compare with bsame.py, claim and load only a newly reserved changed B. Do not repeat the current claim, load or diagnostic.')
rows='\n'.join(f"| {v['P']} | {v['visits_4778e5856e']} | {v['visits_5a8871ff1c']} |" for v in counts.get('regions',[]))
text=f'''atetframe263 continuation of atetframe261: fixed native stack release prefix.

Candidate commits: a7da7f68dd Enumerate fixed native stack release offsets at compile time; 5ae22834ce Terminate fixed native stack release at the clipped prefix end. Generated source commit: {source}. Design basis: kprog/docs/design.md, specialize a once-verified faithful ISA interpreter to the target native code. The clipped fixed release uses compile-time offsets and ends at the first excluded byte. Ordered independent byte reads, signed-wrap behavior and intersecting tags are preserved. All 28 focused tests pass, including 27,204 release comparisons. The initial package-form test invocation had two import errors; the suite passed with PYTHONPATH=kprog/arm64.

Retained B at 5a8871ff1c remains refused: processed 16,777,217; first refusal B125791, paired restore P0x18e8. Exact-object diagnostic coverage validated. Each instruction count stays with its object and source commit.

| Native region | Visits at 4778e5856e | Visits at 5a8871ff1c |
| --- | ---: | ---: |
{rows}

At the leading P0x1978 site B78818, retained tail states show ten R5 cursor forms (recorded examples 80 through 136 by 8) and ten corresponding R6 arena offsets (recorded examples 224 through 280 by 8). Incoming state records cover the retained rotating log; the instruction counts cover the complete diagnostic run. The diagnostic was collected once; the ordinary indexed refusal is unchanged.

The c649b70351 candidate measured 584 B and was saved and dropped after frame preparation. The 5ae22834ce candidate generated successfully in 432.4 seconds, with {abs(frame.get('deepest_direct_access',0))} B frame and {frame.get('instructions','pending')} instruction slots. bsame reports a different B. vindex claim exit 1 reserved its single first load. Loads use verification commit c65d03ba6587a59916d4e33853e8757c12664b10, a 16 GiB guest and the retained kernel. Generation alone had the 6 GiB process limit.

State: {state['state']}. Indexed new verdicts: {[v.get('status') for v in loads]}. Error: {state.get('error') or 'none'}.
Named application counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts remain with the coordinator census.

Exact next step: {nextstep}
Background jobs: {pids}. Generation PID 1105220 has exited successfully. The completion driver collects the existing Spark result, indexes its verdict, lands atetframe261 on acceptance or saves and drops it on refusal, then commits this receipt. The load result is expected within 5-15 minutes of Spark dispatch. Raw outputs: {R}/atetframe261-001-result.tar.gz, load-results.json, complete.json and completion.log. Relay request: spark-relay/req/atetframe263-1.sh; it is never resubmitted. The request was still queued with no relay response when this session ended. Worktree: /var/tmp/kprog-worktrees/kprog-atetframe261, created at 04:14Z, TTL at most 3 hours. The completion driver has a 15-minute collection deadline and drops the worktree on a collection error. If collection times out, preserve the claim and collect the existing archive when available.
Blockers: {state.get('error') or ('none' if accepted else 'first-load result pending' if not loads else 'named request remains refused')}.
'''
dest=M/'kprog/results/verify-tasks/atetframe261';dest.mkdir(parents=True,exist_ok=True)
for p in [dest/'README.md',dest/'result.md',R/'result.md',C/'cx/atetframe261/result.md',C/'cx/atetframe263/result.md']:p.write_text(text)
for n in ['source-commit.txt','focused-tests.log','prior-verdict.json','prior-vlog.txt','exact-object-counts.json','instruction-evidence.json','diagnostic-complete.json','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','load-results.json','complete.json','prepare-candidate.py','load.py','load-server.py','collect.py','completion263.py','report263.py']:
 if (R/n).exists():shutil.copyfile(R/n,dest/n)
for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
for p in (R/'results').glob('*/*'):
 if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
msg=R/'receipt-message.txt';msg.write_text('Record fixed stack-release frame and exact-object verification evidence\n')
with (R/'receipt-commit.log').open('a') as log:
 p=subprocess.run([str(C/'csub/commit.sh'),'atetframe263',str(msg),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
(R/'receipt-commit.rc').write_text(str(p.returncode)+'\n')
if p.returncode:raise RuntimeError('receipt commit exit '+str(p.returncode))
(R/'receipt-head.txt').write_text(subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True))
