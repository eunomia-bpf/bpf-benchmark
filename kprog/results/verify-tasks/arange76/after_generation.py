from pathlib import Path
import os,select,subprocess,json,traceback
R=Path('/workspaces/kprog-raw/arange76');pid=int((R/'pipeline.pid').read_text());status=dict(pipeline_pid=pid)
try:
 try:
  fd=os.pidfd_open(pid);select.select([fd],[],[]);os.close(fd)
 except ProcessLookupError:pass
 status['generation_rc']=int((R/'generation-exit.txt').read_text())
 if status['generation_rc']==0:
  status['comparison_rc']=int((R/'comparison-exit.txt').read_text())
  if status['comparison_rc']==0:
   p=subprocess.run(['python3',str(R/'submit.py')],stdin=subprocess.DEVNULL,capture_output=True,text=True)
   (R/'submission.log').write_text(p.stdout+p.stderr);status['submission_rc']=p.returncode
   if (R/'jobs.json').exists():status['jobs']=json.loads((R/'jobs.json').read_text())
except Exception:status['error']=traceback.format_exc()
finally:
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','arange76'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/'worktree-drop.log').write_text(p.stdout+p.stderr);status['worktree_drop_rc']=p.returncode
 (R/'after-generation.json').write_text(json.dumps(status,indent=2)+'\n')
 print(json.dumps(status))
