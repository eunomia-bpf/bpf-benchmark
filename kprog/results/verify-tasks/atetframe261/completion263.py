from pathlib import Path
import subprocess, time, json, traceback, os, signal
R=Path('/workspaces/kprog-raw/atetframe261');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator')
(R/'completion-started').open('x').close()
def run(name,args):
 with (R/name).open('w') as log:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 (R/(name+'.rc')).write_text(str(p.returncode)+'\n')
 if p.returncode:raise RuntimeError(name+' exit '+str(p.returncode))
state='pending';accepted=False;error=None
try:
 deadline=time.monotonic()+900
 archive=R/'atetframe261-001-result.tar.gz'
 while not archive.exists():
  if time.monotonic()>deadline:raise TimeoutError('Existing Spark result archive pending; preserve claim and relay request')
  time.sleep(3)
 run('collect.log',['python3',str(R/'collect.py')])
 loads=json.loads((R/'load-results.json').read_text());accepted=any(v['status']=='accepted' for v in loads)
 run('land.log' if accepted else 'drop.log',['bash',str(C/'wt.sh'),'land' if accepted else 'drop','atetframe261'])
 state='landed' if accepted else 'saved-and-dropped'
except Exception as exc:
 error=str(exc);(R/'completion-error.txt').write_text(traceback.format_exc())
 if Path('/var/tmp/kprog-worktrees/kprog-atetframe261').exists():
  try:run('blocked-drop.log',['bash',str(C/'wt.sh'),'drop','atetframe261']);state='saved-and-dropped-pending-collection'
  except Exception:pass
(R/'complete.json').write_text(json.dumps(dict(state=state,accepted=accepted,error=error,source_commit=(R/'source-commit.txt').read_text().strip()),indent=2)+'\n')
run('completion-receipt.log',['python3',str(R/'report263.py')])
if (R/'load-results.json').exists():
 pid=int((R/'load-server.pid').read_text());cmd=Path('/proc')/str(pid)/'cmdline'
 if cmd.exists() and str(R/'load-server.py').encode() in cmd.read_bytes():os.kill(pid,signal.SIGTERM)
