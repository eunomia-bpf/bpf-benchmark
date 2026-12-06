import datetime,json,shutil,subprocess,sys
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit99')
D=Path('/workspaces/repository/kprog/results/verify-tasks/xtetlimit99')
C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xtetlimit99/result.md')
phase=sys.argv[1]
D.mkdir(parents=True,exist_ok=True)
results=json.loads((R/'load-results-all.json').read_text()) if (R/'load-results-all.json').exists() else []
final=json.loads((R/'finalization.json').read_text()) if (R/'finalization.json').exists() else {}
accepted=sum(x['status']=='accepted' for x in results)
landed=final.get('action')=='land' and final.get('exit')==0
count=accepted if landed else 0
candidate=(R/'source-commit.txt').read_text().strip()
active=json.loads((R/'active-processes.json').read_text())
if phase=='complete':
 active['pipeline_finished']=True; active['finalization']=final
 (R/'active-processes.json').write_text(json.dumps(active,indent=2)+'\n')
status='finished' if phase=='complete' else 'running'
nextstep=('Cover the other twelve still-refused Tetragon requests from the landed source, with bsame comparison and one indexed load per changed B.' if landed else 'Inspect the representative verdicts and their first-stop instruction. If still refused, restore '+candidate[:10]+' from the saved task commits and address the measured P0x21a4 cursor signatures without changing native comparisons, arithmetic, or lifetimes.')
text=f"""xtetlimit99: saved-cell tag lowering; validation {status}.
Production candidate {candidate[:10]} Encode saved scalar tags with equivalent byte arithmetic (+1759/-53 across nine files; includes restored 17634e2119). Landing state: {json.dumps(final) if final else 'pending representative verdicts'}.
Tetragon retained landed acceptances 0/14 -> {count}/14; representatives 0/2 -> {accepted if landed else 0}/2. Other applications were not generated or loaded.
One diagnostic of prior B digest 5db4cac083ad1e12c230f9a6489af2ec5de03a0a351c081d53bf686fdefb042b completed. B30414/P0x16c0 has 13 pre-instruction records, all R4=6. P0x21a4/B37452 has 889 normalized pre-state signatures and 74 cursor annotations before the mask; B37460 has one after the mask. Full raw capture is retained compressed under /workspaces/kprog-raw/xtetlimit99/diagnostic/.
The candidate preserves all 256 byte tags; exact emitted statements compile to six bytecode instructions without conditional branches. Restored cursor recognition checks: 17 cases, 106938 advance steps. Native comparisons, modulo-2^32 arithmetic and stack lifetimes remain.
Representative results: {json.dumps(results) if results else 'indexed first-load pipeline active'}. Generation completed for both requests; frames are 504 B and each B has 66523 instruction slots. Both bsame comparisons differ from their xtetlimit98 B.
Next: {nextstep}
"""
if phase!='complete':text+=f"Active pipeline PID {active['pipeline_pid']}; expected finish {active['expected_finish_utc']}. It writes load-results-all.json and runs finalize.py to land on a named acceptance or save/drop on refusals, then commits the completion receipt. Worktree {active['worktree']} was created at {active['worktree_created_utc']}; TTL is three hours.\n"
text+='Blocker: no named acceptance has been recorded for the candidate yet.\n' if not accepted else ''
(R/'result.md').write_text(text);C.write_text(text)
(D/'README.md').write_text(text+'\nMeasured instruction evidence and checks are recorded alongside this receipt; raw logs remain on the PVC.\n')
(D/'result.md').write_text(text)
(D/'counts.tsv').write_text('application\taccepted_before\taccepted_after\ttotal\n'+f'tetragon\t0\t{count}\t14\n')
for p in R.iterdir():
 if p.is_file() and (p.suffix in ('.json','.py','.c','.tsv') or p.name in ['analysis.md','source-commit.txt','production-message.txt','emitted-equivalence.log','cursor-tests.log']):shutil.copy2(p,D/p.name)
for name in ['identity.json','histogram.json','analyze.py','run.sh','visits.json','start.utc','end.utc','exit','analyze.exit']:
 p=R/'diagnostic'/name
 if p.exists():shutil.copy2(p,D/('diagnostic-'+name))
for pattern in ['*-vlog.txt','*-comparison.txt']:
 for p in R.glob(pattern):shutil.copy2(p,D/p.name)
message=R/(phase+'-receipt-message.txt');message.write_text('Record saved-cell '+('diagnostic and candidate checks' if phase!='complete' else 'representative verdicts and task disposition')+'\n')
paths=[str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file()]
with (R/(phase+'-receipt-commit.log')).open('w') as log:
 run=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','xtetlimit99',str(message),*paths],cwd='/workspaces/repository',stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
if run.returncode:raise SystemExit(run.returncode)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository',text=True).strip()
(R/(phase+'-receipt-commit.txt')).write_text(commit+'\n')
with C.open('a') as f:f.write('Receipt commit '+commit+'.\n')
print(json.dumps({'phase':phase,'receipt_commit':commit,'landed':landed,'results':results}))
