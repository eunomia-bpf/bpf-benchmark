from pathlib import Path
import subprocess,json,time,traceback,os
R=Path('/workspaces/kprog-raw/atetframe205')
CTL=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
W='/var/tmp/kprog-worktrees/kprog-atetframe205'
def run(name,args):
 with (R/name).open('w') as f:
  p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (R/(name+'.rc')).write_text(str(p.returncode)+'\n')
 return p.returncode
def state(s):
 (R/'pipeline-state.json').write_text(json.dumps(dict(state=s,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),pid=os.getpid()),indent=2)+'\n')
try:
 state('generation')
 if run('generation-driver.log',['bash',str(R/'generate.sh')]):raise RuntimeError('generation failed')
 state('frame-and-comparison')
 if run('frame.log',['python3',str(R/'frame.py')]):raise RuntimeError('frame or comparison failed')
 state('claim-and-dispatch')
 rc=run('prepare.log',['python3',str(R/'prepare-candidate.py')])
 if rc:
  evidence=json.loads((R/'frame-evidence.json').read_text())
  if evidence['deepest_direct_access'] < -512:state('frame-exceeds-512')
  else:raise RuntimeError('preparation failed')
 elif (R/'schedule.done').exists():
  state('first-load')
  deadline=time.time()+1200
  archive=R/'atetframe205-001-result.tar.gz'
  while not archive.exists() and time.time()<deadline:time.sleep(10)
  if not archive.exists():raise RuntimeError('result collection pending; preserve reservation and remote job')
  if run('collect.log',['python3',str(R/'collect.py')]):raise RuntimeError('collection failed; preserve result archive')
  state('verdict-indexed')
 else:state('retained-or-busy')
 current=json.loads((R/'pipeline-state.json').read_text())['state']
 accepted=(R/'load-results.json').exists() and any(v['status']=='accepted' for v in json.loads((R/'load-results.json').read_text()))
 if (R/'candidate-comparisons.json').exists():
  accepted=accepted or any(v.get('retained',{}).get('verdict')=='accepted' for v in json.loads((R/'candidate-comparisons.json').read_text()))
 op='land' if accepted else 'drop'
 if run('worktree-finish.log',['bash',str(CTL/'wt.sh'),op,'atetframe205']):raise RuntimeError('worktree '+op+' needs recovery')
 if (R/'server.pid').exists():
  try:os.kill(int((R/'server.pid').read_text()),15)
  except ProcessLookupError:pass
 (R/'complete.json').write_text(json.dumps(dict(state=current,worktree=op,accepted=accepted,source_commit='4d6f91b18c'),indent=2)+'\n')
 state('complete')
except Exception:
 (R/'pipeline.error').write_text(traceback.format_exc());state('needs-continuation')
