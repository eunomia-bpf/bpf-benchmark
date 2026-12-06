from pathlib import Path
import time,subprocess
R=Path('/workspaces/kprog-raw/aframe180');deadline=time.monotonic()+7800
while time.monotonic()<deadline:
 if (R/'driver.done').exists():break
 time.sleep(30)
else:
 if Path('/var/tmp/kprog-worktrees/kprog-aframe180').exists():
  p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','aframe180'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  (R/'cleanup-guard.log').write_text(p.stdout+p.stderr);p.check_returncode();(R/'worktree-removed.txt').write_text('removed at lifecycle deadline\n')
 if not (R/'driver.done').exists():
  (R/'pipeline-error.txt').write_text('Collection incomplete at 130-minute lifecycle deadline; continue existing records and jobs without repeating retained loads.\n')
  subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)
