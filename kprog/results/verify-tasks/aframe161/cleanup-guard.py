from pathlib import Path
import time,subprocess,json
R=Path('/workspaces/kprog-raw/aframe161');time.sleep(7800)
W=Path('/var/tmp/kprog-worktrees/kprog-aframe161')
if W.exists():
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','aframe161'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/'cleanup-guard.log').write_text(p.stdout+p.stderr);p.check_returncode();(R/'worktree-removed.txt').write_text('removed by 130-minute lifecycle guard\n')
if not (R/'driver.done').exists():
 (R/'pipeline-error.txt').write_text('Collection remains incomplete at the lifecycle deadline; continue from records.json and jobs.json without repeating retained loads.\n')
 subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)
