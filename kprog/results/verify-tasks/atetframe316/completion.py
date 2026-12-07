from pathlib import Path
import subprocess,json,time,traceback,datetime
R=Path('/workspaces/kprog-raw/atetframe316');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe316');D=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe316');deadline=datetime.datetime.fromisoformat('2026-12-07T12:18:00+00:00').timestamp()
def run(args,name):
 with (R/name).open('w') as f:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
def wait_for(p,error=None):
 while not p.exists():
  if error and error.exists():raise RuntimeError(error.read_text()[-700:])
  if time.time()>deadline:raise TimeoutError('completion deadline reached')
  time.sleep(3)
def save(state):
 (R/'completion-state.json').write_text(json.dumps(state,indent=2)+'\n');run(['python3',str(R/'write-receipt.py')],'write-final-receipt.log')
 (R/'receipt-message-final.txt').write_text('Record independent return-tag lowering and first checker outcome\n')
 paths=sorted(str(p.relative_to('/workspaces/repository')) for p in D.iterdir() if p.is_file())
 run(['bash',str(C/'csub/commit.sh'),'atetframe316-final',str(R/'receipt-message-final.txt'),*paths],'receipt-commit-final.log')
try:
 wait_for(R/'receipt.ready');wait_for(R/'prepare.done',R/'prepare.error')
 record=json.loads((R/'candidate-comparisons.json').read_text())[0]
 state=dict(state='comparison complete',tetragon='0/1')
 if record['claim_exit']==1:
  wait_for(R/'atetframe316-001-result.tar.gz')
  for name in ['collect.py','map-verdict.py','loop-evidence.py']:run(['python3',str(R/name)],name+'.completion.log')
  verdict=json.loads((R/'load-results.json').read_text())[0]['status']
  state['details']=(R/'post-BZEDvA.context.vlog.txt').read_text().strip()
  ev=json.loads((R/'candidate-instruction-evidence.json').read_text());first=ev.get('first_refusal',{})
  if first:state['details']+='; first refusal P='+str(first.get('P'))
  state['state']='changed B first verdict recorded'
 elif record['claim_exit']==0:
  verdict=record['retained']['verdict'];state.update(state='retained verdict reused',details=record['comparison']+'; verdict '+str(verdict)+'; log '+record['retained']['log'])
 else:
  verdict='busy';state.update(state='busy reservation; zero loads',details='Read post-BZEDvA.claim.json to collect the owner verdict.')
 if verdict=='accepted':
  run(['bash',str(C/'wt.sh'),'land','atetframe316'],'land.log');state.update(state='accepted and landed',tetragon='1/1',next='Named request is accepted; the coordinator census records application-wide counts at landed source.');state['details']+='; '+(R/'land.log').read_text()[-500:]; state['landed_commits']=subprocess.check_output(['git','-C','/workspaces/repository','log','-60','--format=%h %s'],text=True).split('\n'); state['landed_commits']='; '.join(x for x in state['landed_commits'] if 'Keep the saved link-register tag independent' in x or 'Carry native byte-comparison lowering into the next return-tag step' in x)
 else:
  run(['bash',str(C/'wt.sh'),'drop','atetframe316'],'drop.log');state['state']+='; committed candidates saved and worktree removed';state['next']='Read candidate-instruction-evidence.json and candidate-loop-evidence.json, compare the first refusal with B222136 / P0x1d48 / 2797109 and B123173 / P0x1b7c / 3416031, then change the next measured native value while preserving semantics and flags. Restore candidates 07ea518fc0 and 853c26a543 in a fresh task worktree and load only a changed B once. A busy claim first requires its owner verdict.'
 save(state)
except Exception:
 err=traceback.format_exc();(R/'completion-error.txt').write_text(err)
 state=dict(state='continuation required',details=err[-900:],tetragon='0/1',next='Read completion-error.txt and preserved generation, comparison and load outputs. Resume the first incomplete step without repeating a claim or load; restore committed candidates in a fresh worktree if needed.')
 if W.exists() and (R/'generate.rc').exists():
  try:run(['bash',str(C/'wt.sh'),'drop','atetframe316'],'drop-after-error.log')
  except Exception:state['details']+='; worktree removal failed; inspect drop-after-error.log'
 save(state)
