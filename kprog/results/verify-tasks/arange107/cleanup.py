from pathlib import Path
import subprocess,time,json,datetime
R=Path('/workspaces/kprog-raw/arange107');pid=int((R/'pipeline.pid').read_text());deadline=time.monotonic()+9000
while True:
 p=Path('/proc')/str(pid)/'stat'
 if not p.exists() or p.read_text().split()[2]=='Z':break
 if time.monotonic()>deadline:raise TimeoutError('pipeline remains active; worktree reaper owns TTL cleanup')
 time.sleep(5)
with (R/'worktree-drop.log').open('x') as log:
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','arange107'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
assert p.returncode==0
(R/'worktree-cleanup.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
