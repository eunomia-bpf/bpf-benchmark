from pathlib import Path
import subprocess,time,json,traceback,os,signal
R=Path('/workspaces/kprog-raw/atetframe299');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');W=Path('/var/tmp/kprog-worktrees/kprog-atetframe299')
deadline=time.monotonic()+1500
state=dict(state='pending-first-load',accepted=False,error=None)
def run(name,args):
 with (R/name).open('w') as log:q=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 (R/(name+'.rc')).write_text(str(q.returncode)+'\n')
 if q.returncode:raise RuntimeError(name+' exit '+str(q.returncode))
try:
 archive=R/'atetframe299-002-result.tar.gz'
 while not archive.exists():
  if time.monotonic()>deadline:raise TimeoutError('Spark first-load result archive pending; reservation retained, do not dispatch another load')
  time.sleep(3)
 if not (R/'load-results.json').exists():run('collect.log',['python3',str(R/'collect.py')])
 run('map-verdict.log',['python3',str(R/'map-verdict.py')]);run('loop-evidence.log',['python3',str(R/'loop-evidence.py')])
 loads=json.loads((R/'load-results.json').read_text());state['accepted']=any(v['status']=='accepted' for v in loads)
 if state['accepted']:
  run('land.log',['bash',str(C/'wt.sh'),'land','atetframe299'])
  state['state']='landed'
  messages=['Retain native word-copy counter and invariant bound through lowering','Dispatch native copy lowering through the arm64 ISA module','Use native W induction for recognized word-copy loops']
  rows=subprocess.check_output(['git','-C','/workspaces/repository','log','-80','--format=%H%x09%s'],text=True).splitlines()
  actual=[next(row.split('\t',1)[0] for row in rows if row.split('\t',1)[1]==m) for m in messages]
  prov=json.loads((R/'candidate-provenance.json').read_text());prov['landed_commits']=actual;(R/'candidate-provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
 else:
  run('drop.log',['bash',str(C/'wt.sh'),'drop','atetframe299']);state['state']='saved-and-dropped'
except Exception as e:
 state['error']=str(e);(R/'completion-error.txt').write_text(traceback.format_exc())
 if W.exists():
  try:run('blocked-drop.log',['bash',str(C/'wt.sh'),'drop','atetframe299']);state['state']='saved-and-dropped-pending-step'
  except Exception:state['state']='worktree-removal-error'
(R/'complete.json').write_text(json.dumps(state,indent=2)+'\n')
run('completion-report.log',['python3',str(R/'report.py')])
if (R/'load-results.json').exists():
 pid=int((R/'load-server.pid').read_text());p=Path('/proc')/str(pid)/'cmdline'
 if p.exists() and str(R/'load-server.py').encode() in p.read_bytes():os.kill(pid,signal.SIGTERM)
