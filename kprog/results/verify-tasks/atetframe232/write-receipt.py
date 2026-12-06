from pathlib import Path
import json,subprocess,shutil,datetime,sys
R=Path('/workspaces/kprog-raw/atetframe232');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe232');D.mkdir(parents=True,exist_ok=True)
def read(name,default=None):
 p=R/name;return json.loads(p.read_text()) if p.exists() else default
source=(R/'source-commit.txt').read_text().strip();state=read('pipeline-state.json',{'state':'generation'});frame=read('frame-evidence.json');complete=read('complete.json');verdicts=read('load-results.json',[]);accepted=bool(complete and complete['accepted'])
summary=''
for v in verdicts:
 p=subprocess.run(['python3',str(C/'tools/vlog.py'),v['log']],stdin=subprocess.DEVNULL,capture_output=True,text=True);summary+=p.stdout
if summary:(R/'vlog.txt').write_text(summary)
error=(R/'pipeline.error').read_text() if (R/'pipeline.error').exists() else ''
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')}
text=f'''post-BZEDvA measured fixed-release coordinate lowering.

Retained B at e15887d196 remains refused at processing limit: 16,777,217 instructions, frame 504 B, first refusal B231568/P0x598. The atetframe227 capture is complete: all 16,777,217 visits and sequence 0..16,777,216, zero gaps. Independently summing 233,074 counters gives 22,498 visited slots. Leading measured group P0x1978, add sp, sp, #80, accounts for 3,205,254 visits.

Candidate {source}: restore the e15887d196 interpreter route on current master, then enumerate fixed-release bytes with unsigned arena coordinates. Byte writes and independent environment reads remain in the same ascending order, followed by identical clipped tag resets. Design basis: design.md step 2 specializes the faithful interpreter to P, compiles B, and submits B to the stock checker. Focused validation: 61 tests pass, covering release clipping, ordered reads and signed wrapping endpoints. No timing, application source, kernel or checker changes.

State: {state['state']}. Frame measurement: {json.dumps(frame) if frame else 'generation running; measurement follows generation'}.
Comparison: {(R/'preload-bsame.txt').read_text().strip() if (R/'preload-bsame.txt').exists() else 'pending generation'}.
Completion: {json.dumps(complete)}.
{summary}
Counts before -> after, named cohort: Tetragon 0/1 -> {int(accepted)}/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Full application totals belong to the coordinator census. Each B keeps its own recorded verdict. Newly generated B is loaded only after frame <=512 B, canonical comparison and vindex claim exit 1; exit 0 reuses a retained verdict and exit 3 defers.

Background PIDs: {json.dumps(pids)}. Raw outputs: {R}. Expected generation 2-10 minutes after startup; guest result 5-15 minutes after transfer. The finite pipeline measures, compares, loads one eligible changed B, records its verdict, lands a named gain or saves/drops the candidate, stops its own transfer server and commits a completion receipt.

Exact next step: '''
if complete:
 if accepted:text+='Read the landed commit and keep its named acceptance for the next census.\nBlocker: none.\n'
 elif frame and frame['deepest_direct_access'] < -512:text+='Use frame-evidence.json deepest_first_access and captured ordered MIR to reduce the measured frame while preserving the release coordinate semantics; restore saved candidate '+source+' in a fresh task worktree. No claim or load occurred for the excess frame.\nBlocker: generated frame exceeds 512 B.\n'
 else:text+='Read the indexed verdict and its instruction mapping; make one measured equivalent lowering in a fresh task worktree.\nBlocker: the named request has no accepted landed B.\n'
else:text+='Read pipeline-state.json and the completion receipt. If outputs are incomplete, inspect the recorded PIDs and continue only the missing step without regenerating B or repeating a load.\nBlocker: '+(error.strip() if error else 'generation or guest completion pending; pipeline owns the remaining steps')+'\n'
(R/'result.md').write_text(text);(D/'README.md').write_text(text);(D/'result.md').write_text(text);(C/'cx/atetframe232/result.md').write_text(text)
files=['measured-cause.json','restored-paths.json','focused-tests.log','release-tests.log','source-commit.txt','staged-stat.txt','production-message.txt','capture_gen.py','generate.sh','frame.py','prepare-candidate.py','load.py','server.py','collect.py','pipeline.py','write-receipt.py','pipeline-state.json','frame-evidence.json','frame.log','candidate-comparisons.json','candidate-frame-measurements.json','preload-bsame.txt','post-BZEDvA.claim.json','post-BZEDvA.claim.rc','post-BZEDvA.context.json','complete.json','pipeline.error','load-results.json','vlog.txt','worktree-finish.log']
for name in files:
 p=R/name
 if p.exists():shutil.copy2(p,D/name)
if verdicts:
 for v in verdicts:
  p=Path(v['log']);shutil.copy2(p,D/p.name)
 for p in (R/'results/atetframe232-001').glob('*spark-identity.json'):shutil.copy2(p,D/p.name)
(R/'receipt-message.txt').write_text('Record post-BZEDvA measured release coordinate lowering'+(' completion' if len(sys.argv)>1 else '')+'\n')
paths=[str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file()]
p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe232',str(R/'receipt-message.txt'),*paths],stdin=subprocess.DEVNULL)
raise SystemExit(p.returncode)
