import datetime,json,shutil,subprocess,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit100')
D=Path('/workspaces/repository/kprog/results/verify-tasks/xtetlimit100')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xtetlimit100/result.md')
phase=sys.argv[1]
D.mkdir(parents=True,exist_ok=True)
results=json.loads((R/'load-results-all.json').read_text()) if (R/'load-results-all.json').exists() else []
final=json.loads((R/'finalization.json').read_text()) if (R/'finalization.json').exists() else {}
active=json.loads((R/'active-processes.json').read_text())
finished=phase=='complete'
if finished:
 active.update(pipeline_finished=True,finalization=final)
 (R/'active-processes.json').write_text(json.dumps(active,indent=2)+'\n')
candidate=(R/'source-commit.txt').read_text().strip()
landed=final.get('action')=='land' and final.get('exit')==0
count=sum(x['status']=='accepted' for x in results) if landed else 0
frames=json.loads((R/'frames.json').read_text()) if (R/'frames.json').exists() else []
comparisons={p.stem:p.read_text().strip() for p in R.glob('*-comparison.txt')}
verdicts={p.stem:p.read_text().strip() for p in R.glob('*-vlog.txt')}
nextstep=('Generate the other twelve Tetragon requests that still lack a retained acceptance from landed source; compare each B with its most recent retained B and claim/load changed B once.' if landed else 'Read finalization.json, load-results-all.json and the representative vlog summaries. If refused, map the new first-stop B to P and measure the cursor signatures for that B before choosing the next lowering; restore saved candidate '+candidate[:10]+' only as the starting source for that bounded change.')
if not finished:
 nextstep='After pipeline PID '+str(active['pipeline_pid'])+' exits, read finalization.json and the completed receipt. '+nextstep
text=f'''xtetlimit100: fused cursor first-use lowering; validation {'finished' if finished else 'running'}.
Production candidate {candidate[:10]} Fuse the bounded cursor copy with its native low-bit use (+1766/-53 across nine files, including restored cef130f822).
Predecessor cef130f822: both representatives refused with one actual indexed load, processed 16777217, frame 504 B. First stop B31828 maps to P0x1d71. No predecessor B was loaded again.
Prior capture P0x21a4/B37452 records 889 normalized pre-instruction signatures and 74 cursor annotations; after the mask there is one normalized annotation. That capture belongs to its earlier B.
Current lowering recognizes the sole-entry MOV/AND pair, fuses its low-bit result, and retains the native AND's flags, full-width later cursor observations, native comparisons, modulo-2^32 arithmetic and stack lifetimes.
Checks: 20 rejected recognition variants, 106938 advances, 19564 empty iterations, 6710 early exits; exact emitted arithmetic passes 821248 boundary pairs and compiles to eight BPF instruction slots with zero conditional branches.
Tetragon retained landed acceptances: 0/14 -> {count}/14. Other applications were not generated or loaded.
Representative results: {json.dumps(results) if results else 'pending'}.
Frames: {json.dumps(frames) if frames else 'pending generation'}.
Comparisons: {json.dumps(comparisons) if comparisons else 'pending generation'}.
Verdict summaries: {json.dumps(verdicts) if verdicts else 'pending'}.
Disposition: {json.dumps(final) if final else 'pipeline lands on a named gain, otherwise saves and drops the task worktree'}.
Next: {nextstep}
'''
if not finished:
 text+=f"Active pipeline PID {active['pipeline_pid']}; expected finish {active['expected_finish_utc']}. Raw output {R}/; generation.exit, load-driver.exit, finalization.json and finalization.exit record completion. Worktree {active['worktree']}; created {active['worktree_created_utc']}, expires within three hours.\n"
text+='Blockers: '+('no named acceptance recorded for this candidate yet.' if not landed else 'none for the landed representative step.')+'\n'
(R/'result.md').write_text(text);C.write_text(text);(D/'README.md').write_text(text);(D/'result.md').write_text(text)
(D/'counts.tsv').write_text('application\taccepted_before\taccepted_after\ttotal\n'+f'tetragon\t0\t{count}\t14\n')
for p in R.iterdir():
 if p.is_file() and (p.suffix in ('.json','.py','.c','.tsv') or p.name in ('analysis.md','source-commit.txt','production-message.txt','cursor-tests.log') or p.name.endswith(('-vlog.txt','-comparison.txt'))):
  shutil.copy2(p,D/p.name)
message=R/(phase+'-receipt-message.txt');message.write_text('Record cursor first-use '+('verdicts and task disposition' if finished else 'lowering checks and active validation')+'\n')
paths=[str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file()]
with (R/(phase+'-receipt-commit.log')).open('w') as log:
 run=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','xtetlimit100',str(message),*paths],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
if run.returncode:raise SystemExit(run.returncode)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository',text=True).strip()
(R/(phase+'-receipt-commit.txt')).write_text(commit+'\n')
with C.open('a') as f:f.write('Receipt commit '+commit+'.\n')
print(json.dumps({'phase':phase,'receipt_commit':commit,'landed':landed,'results':results}))
