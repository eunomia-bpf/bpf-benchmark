from pathlib import Path
import subprocess,time,json,traceback,os,signal
R=Path('/workspaces/kprog-raw/atetframe259');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
(R/'pipeline-started').open('x').close()
def run(name,args):
 with (R/name).open('w') as log:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 (R/(name+'.rc')).write_text(str(p.returncode)+'\n')
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
def await_file(p,seconds):
 deadline=time.monotonic()+seconds
 while not p.exists():
  if time.monotonic()>deadline:raise TimeoutError(str(p)+' absent; retain the existing claim and relay request for collection')
  time.sleep(3)
def read(n):return json.loads((R/n).read_text()) if (R/n).exists() else []
source=(R/'source-commit.txt').read_text().strip()
state='blocked';accepted=False;error=None
try:
 await_file(R/'generate.rc',1200)
 if (R/'generate.rc').read_text().strip()!='0':raise RuntimeError('generation failed')
 run('frame.log',['python3',str(R/'frame.py')])
 run('prepare.log',['python3',str(R/'prepare-candidate.py')])
 if (R/'jobs.json').exists():
  await_file(R/'atetframe259-001-result.tar.gz',900)
  run('collect.log',['python3',str(R/'collect.py')])
 loads=read('load-results.json');comparisons=read('candidate-comparisons.json')
 accepted=any(v['status']=='accepted' for v in loads) or any(v.get('retained',{}).get('verdict')=='accepted' for v in comparisons)
 run('land.log' if accepted else 'drop.log',['bash',str(C/'wt.sh'),'land' if accepted else 'drop','atetframe259'])
 state='landed' if accepted else 'saved-and-dropped'
except Exception as exc:
 error=str(exc);(R/'pipeline-error.txt').write_text(traceback.format_exc())
 # Preserve the committed candidate without keeping a task worktree past its TTL.
 w=Path('/var/tmp/kprog-worktrees/kprog-atetframe259')
 if w.exists():
  try:run('blocked-drop.log',['bash',str(C/'wt.sh'),'drop','atetframe259']);state='saved-and-dropped-pending-collection'
  except Exception:pass
(R/'complete.json').write_text(json.dumps(dict(state=state,accepted=accepted,error=error,source_commit=source),indent=2)+'\n')
run('completion-receipt.log',['python3',str(R/'report.py')])
pidfile=R/'load-server.pid'
if (R/'load-results.json').exists() and pidfile.exists():
 pid=int(pidfile.read_text());cmd=Path('/proc')/str(pid)/'cmdline'
 if cmd.exists() and str(R/'load-server.py').encode() in cmd.read_bytes():os.kill(pid,signal.SIGTERM)
