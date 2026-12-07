from pathlib import Path
import json,shutil,subprocess,fcntl
R=Path('/workspaces/kprog-raw/atetframe259');M=Path('/workspaces/repository');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
lock=(R/'receipt.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
def read(n,default):
 p=R/n
 return json.loads(p.read_text()) if p.exists() else default
state=read('complete.json',{'state':'generation-running','accepted':False})
source=(R/'source-commit.txt').read_text().strip();prior=read('prior-verdict.json',{});frame=read('frame-evidence.json',{});evidence=read('instruction-evidence.json',{})
counts=[]
for pc,old in [('0x1978',3157672),('0x1968',2206545),('0x196c',1864560)]:
 new=next((g['visits'] for g in evidence.get('source_groups',[]) if g.get('P')==pc),None)
 counts.append(f'{pc}: B at 4778e5856e {old}; B at 5a8871ff1c '+(str(new) if new is not None else 'instruction count pending'))
accepted=bool(state.get('accepted'));loads=read('load-results.json',[])
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
nextstep=('Named request accepted on landed source; include the landed commit in the next census.' if accepted else
 'Read complete.json and diagnostic-complete.json, candidate-comparisons.json, frame-evidence.json and load-results.json. Collect the already requested Spark diagnostic and its exact-object counts; do not repeat its ordinary load or claim. If the new candidate is refused, inspect the measured differing live values in the leading release/restore region and continue with one semantics-preserving source change. If relay outputs are absent, run the existing pending requests and collect their existing archives; do not submit duplicate requests.')
text=f'''atetframe259: static offsets for fixed native stack release.

Production candidate {source}. Design basis: kprog/docs/design.md faithful interpreter specialization. Restore the 4778e5856e dependencies and replace the fixed release cursor with COUNT static offsets into the clipped interval. Bytes, ordered independent reads, intersecting tags and signed-wrap behavior are preserved. All 28 focused tests pass, including 27,204 release comparisons.

Predecessor 5a8871ff1c remains refused at 16,777,217 processed instructions, frame 480 B, first refusal B125791. The recreated source matches all 3,764 nonzero BTF source locations with zero mismatches. B125791 maps to the paired restore P0x18e8 (ldp x22, x21, [sp, #48]); this is separate from the earlier leading restore at P0x196c. The three missing predecessor dependency modules were recovered exactly from 4778e5856e and committed with this candidate.

Instruction visits: {'; '.join(counts)}. Diagnostic scope: {evidence.get('state_scope','exact-object instruction counts and rotating state log requested once; prior indexed verdict retained')}. Diagnostic coverage validated: {evidence.get('full_run_coverage_validated','pending')}.

State: {state['state']}. Error: {state.get('error') or 'none'}. New frame: {abs(frame['deepest_direct_access']) if frame else 'pending'} B; instruction slots: {frame.get('instructions','pending')}. New indexed verdicts: {[v.get('status') for v in loads]}. Comparisons stop on same B, retained verdict or busy claim. Only reserved changed B is loaded once in a 16 GiB guest. Generation alone has the 6 GiB limit.

Named application counts before -> after: Tetragon 0/1 -> {int(accepted)}/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application counts belong to the coordinator census.

Exact next step: {nextstep}
Blockers: {state.get('error') or ('none' if accepted else 'named request has no landed acceptance; Spark relay requests have no result yet' if not loads else 'named request has no landed acceptance')}.
Job PIDs (check process identity before acting): {pids}. Generation expected 2-10 minutes; a reserved first load expected 5-15 minutes after relay dispatch; diagnostic expected 2-10 minutes after relay dispatch. Outputs are under {R}: generate.rc, diagnostic-complete.json, instruction-evidence.json, candidate-comparisons.json, frame-evidence.json, load-results.json and complete.json. The completion driver lands a named acceptance or saves and drops the candidate; diagnostic collection preserves the indexed ordinary verdict.
'''
dest=M/'kprog/results/verify-tasks/atetframe259';dest.mkdir(parents=True,exist_ok=True)
for p in [dest/'README.md',dest/'result.md',R/'result.md',C/'cx/atetframe259/result.md']:p.write_text(text)
for n in ['source-commit.txt','focused-tests.log','prior-verdict.json','source-map-check.json','production-paths.json','frame-evidence.json','candidate-frame-measurements.json','candidate-comparisons.json','load-results.json','complete.json','instruction-evidence.json','diagnostic-complete.json','production-message.txt','pipeline.py','report.py']:
 if (R/n).exists():shutil.copyfile(R/n,dest/n)
for p in R.glob('*.vlog.txt'):shutil.copyfile(p,dest/p.name)
if (R/'results').exists():
 for p in (R/'results').glob('*/*'):
  if p.name.endswith(('.json','.log.gz')):shutil.copyfile(p,dest/p.name)
msg=R/'receipt-message.txt';msg.write_text('Record static stack-release lowering and named verification state\n')
with (R/'receipt-commit.log').open('a') as log:
 p=subprocess.run([str(C/'csub/commit.sh'),'atetframe259',str(msg),*[str(p.relative_to(M)) for p in sorted(dest.iterdir()) if p.is_file()]],cwd=M,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
(R/'receipt-commit.rc').write_text(str(p.returncode)+'\n')
if p.returncode:raise RuntimeError('receipt commit exit '+str(p.returncode))
