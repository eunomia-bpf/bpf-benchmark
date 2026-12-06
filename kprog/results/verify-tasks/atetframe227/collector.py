from pathlib import Path
import time,subprocess,json,datetime,os,signal,traceback
R=Path('/workspaces/kprog-raw/atetframe227');C=Path('/workspaces/.agent-state/kprog-lanes/coordinator');deadline=time.time()+1500
state={'state':'collecting','pid':os.getpid(),'deadline_utc':datetime.datetime.fromtimestamp(deadline,datetime.timezone.utc).isoformat()};(R/'collector-state.json').write_text(json.dumps(state,indent=2)+'\n')
try:
 while not list(R.glob('atetframe227-*-result.tar.gz')) and time.time()<deadline:time.sleep(10)
 if list(R.glob('atetframe227-*-result.tar.gz')):
  with (R/'analysis.log').open('w') as f:p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  (R/'analysis.exit').write_text(str(p.returncode)+'\n');state['state']='analyzed' if p.returncode==0 else 'analysis-error'
 else:state['state']='collection-deadline; inspect worker before continuing'
except Exception:
 (R/'collector.error').write_text(traceback.format_exc());state['state']='collector-error'
finally:
 (R/'collector-state.json').write_text(json.dumps(state,indent=2)+'\n')
 subprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL,check=True)
 msg=R/'collection-message.txt';msg.write_text('Record post-BZEDvA direct processing-loop diagnostic outcome\n')
 dest=Path('/workspaces/repository/kprog/results/verify-tasks/atetframe227')
 with (R/'collection-commit.log').open('w') as f:
  p=subprocess.run(['bash',str(C/'csub/commit.sh'),'atetframe227-collection',str(msg),*[str(x.relative_to('/workspaces/repository')) for x in sorted(dest.iterdir()) if x.is_file()]],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (R/'collector.done').write_text('commit exit '+str(p.returncode)+'\n')
 # Keep the transfer endpoint available on timeout so an already-running worker can upload later.
 if list(R.glob('atetframe227-*-result.tar.gz')):
  pid=int((R/'server.pid').read_text());cmd=Path(f'/proc/{pid}/cmdline')
  if cmd.exists() and str(R/'server.py').encode() in cmd.read_bytes():os.kill(pid,signal.SIGTERM)
