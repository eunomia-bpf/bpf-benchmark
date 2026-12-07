from pathlib import Path
import subprocess,json,time,traceback,datetime
R=Path('/workspaces/kprog-raw/atetframe310');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe310');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe310')
deadline=float((R/'completion-deadline-epoch.txt').read_text())
def run(args,name):
 with (R/name).open('w') as f:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
def wait_for(p,error=None):
 while not p.exists():
  if error and error.exists():raise RuntimeError(error.read_text()[-1000:])
  if time.time()>deadline:raise TimeoutError('deadline; resume from preserved outputs')
  time.sleep(3)
def save(state):
 (R/'completion-state.json').write_text(json.dumps(state,indent=2)+'\n')
 run(['python3',str(R/'write-receipt.py')],'write-final-receipt.log')
 paths=[str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file()]
 (R/'receipt-message-final.txt').write_text('Record aligned word-copy candidate generation and checker outcome\n')
 run(['bash',str(C/'csub/commit.sh'),'atetframe310-final',str(R/'receipt-message-final.txt'),*sorted(paths)],'receipt-commit-final.log')
try:
 wait_for(R/'receipt.ready');wait_for(R/'prepare.done',R/'prepare.error')
 records=json.loads((R/'candidate-comparisons.json').read_text());record=records[0]
 state=dict(state='comparison complete',details=json.dumps(record),tetragon='0/1')
 if record['claim_exit']==1:
  wait_for(R/'atetframe310-001-result.tar.gz')
  for name in ['collect.py','map-verdict.py','loop-evidence.py']:run(['python3',str(R/name)],name+'.completion.log')
  v=json.loads((R/'load-results.json').read_text())[0];verdict=v['status']
  summary=(R/'post-BZEDvA.context.vlog.txt').read_text().strip()
  loop=json.loads((R/'candidate-loop-evidence.json').read_text())
  top=loop.get('most_visited',[])[:1]
  state.update(state='first verdict recorded',details=summary+'; most-visited '+json.dumps(top))
 elif record['claim_exit']==0:
  retained=record['retained'];verdict=retained.get('verdict','unknown')
  if isinstance(verdict,dict):verdict=verdict.get('verdict','unknown')
  state.update(state='retained verdict reused',details=json.dumps(record))
 else:
  verdict='busy';state.update(state='busy reservation; no load',details=json.dumps(record))
 if verdict=='accepted':
  run(['bash',str(C/'wt.sh'),'land','atetframe310'],'land.log')
  state.update(state='accepted and landed',tetragon='1/1',next='Named request is accepted. The coordinator census records application-wide counts at the landed source.');state['details']+='; '+(R/'land.log').read_text()[-800:]
 else:
  run(['bash',str(C/'wt.sh'),'drop','atetframe310'],'drop.log')
  state['state']+='; candidate saved and worktree removed'
  state['details']+='; '+(R/'drop.log').read_text()[-600:]
  state['next']='Use candidate-loop-evidence.json to select the next measured lowering cause. Restore 9815b3f041 and 4007a95e09 in a fresh task worktree on current master; keep each indexed verdict and load only changed B once. For a busy reservation, collect its owner verdict first.'
 save(state)
except Exception:
 error=traceback.format_exc();(R/'completion-error.txt').write_text(error)
 state=dict(state='continuation required',details=error[-1600:],next='Read completion-error.txt and preserved generation/comparison/load outputs; resume the first incomplete step without reloading indexed B. Check task worktree age and save/drop it within its 3-hour TTL.',tetragon='0/1')
 # A completed generation no longer needs the source worktree; preserve it on an incomplete load.
 if W.exists() and (R/'generate.rc').exists():
  try:run(['bash',str(C/'wt.sh'),'drop','atetframe310'],'drop-after-error.log')
  except Exception:state['details']+='; worktree removal: '+traceback.format_exc()[-400:]
 save(state)
