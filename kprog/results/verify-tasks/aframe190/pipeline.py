from pathlib import Path
import time,subprocess,json,traceback
R=Path('/workspaces/kprog-raw/aframe190');deadline=time.monotonic()+1200
try:
 while True:
  p=subprocess.run(['python3',str(R/'stage.py')],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  if p.returncode:raise RuntimeError(p.stdout+p.stderr)
  rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {}
  if (R/'generate.rc').exists() and rec and all(v.get('status') not in ('claimed-for-first-load',) for v in rec.values()):break
  if time.monotonic()>deadline:raise TimeoutError('Pipeline polling limit; preserve current job, claim and output paths for continuation')
  time.sleep(5)
 gain=any(v.get('status')=='accepted' and v.get('B') for v in rec.values())
 cmd=['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land' if gain else 'drop','aframe190']
 p=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,text=True);(R/'worktree-removal.log').write_text(p.stdout+p.stderr);p.check_returncode()
 (R/'worktree-removed.txt').write_text('removed\n')
 if gain:
  h=subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository').decode().strip();(R/'landed.txt').write_text(h+'\n')
 (R/'pipeline.done').write_text('complete\n')
except Exception:
 (R/'pipeline-error.txt').write_text(traceback.format_exc())
finally:
 p=subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,capture_output=True,text=True);(R/'report-final.log').write_text(p.stdout+p.stderr)
 if p.returncode:raise RuntimeError(p.stdout+p.stderr)
