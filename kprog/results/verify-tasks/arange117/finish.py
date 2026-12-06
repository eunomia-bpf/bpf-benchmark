from pathlib import Path
import time,subprocess,json
R=Path('/workspaces/kprog-raw/arange117');pid=int((R/'pipeline.pid').read_text());proc=Path('/proc')/str(pid)/'stat'
while not (R/'worker.done').exists():
 if not proc.exists() or proc.read_text().split(') ',1)[1].startswith('Z '):break
 time.sleep(5)
with (R/'worktree-drop.log').open('xb') as log:
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','arange117'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
(R/'worktree-drop-exit.txt').write_text(str(p.returncode)+'\n')
(R/'cleanup.done').write_text('complete\n')
