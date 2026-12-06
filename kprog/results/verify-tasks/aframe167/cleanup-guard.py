from pathlib import Path
import time,datetime,json,subprocess
R=Path('/workspaces/kprog-raw/aframe167');start=datetime.datetime.fromisoformat(json.loads((R/'before.json').read_text())['time']);deadline=start+datetime.timedelta(minutes=160)
while datetime.datetime.now(datetime.timezone.utc)<deadline:
 if (R/'worktree-removed.txt').exists():break
 time.sleep(20)
else:
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','aframe167'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/'cleanup-guard.log').write_text(p.stdout+p.stderr);p.check_returncode();(R/'worktree-removed.txt').write_text('removed at 160-minute lifecycle deadline\n')
 if not (R/'driver.done').exists():
  (R/'pipeline-error.txt').write_text('Collection incomplete at lifecycle deadline; resume from records.json and jobs.json, retaining every claim and verdict.\n')
  subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL,check=True)
(R/'cleanup-guard.done').write_text('complete\n')
