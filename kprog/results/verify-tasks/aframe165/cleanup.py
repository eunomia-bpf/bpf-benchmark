from pathlib import Path
import time,subprocess,json,os,signal,datetime
R=Path('/workspaces/kprog-raw/aframe165');W=Path('/var/tmp/kprog-worktrees/kprog-aframe165');deadline=json.loads((R/'launch.json').read_text())['cleanup_deadline_epoch']
while time.time()<deadline:
 if (R/'worktree-removed.txt').exists():break
 time.sleep(15)
if W.exists():
 if not (R/'generate.rc').exists():
  pid=int((R/'generate.pid').read_text())
  try:
   if b'aframe165/generate.sh' in Path(f'/proc/{pid}/cmdline').read_bytes():os.killpg(pid,signal.SIGTERM)
  except (FileNotFoundError,ProcessLookupError):pass
  (R/'cleanup-generation-stop.txt').write_text('Generation process group received TERM at the worktree cleanup deadline.\n')
  time.sleep(20)
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','aframe165'],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'cleanup-worktree.log').write_text(p.stdout+p.stderr)
 if p.returncode==0:(R/'worktree-removed.txt').write_text('removed by cleanup deadline\n')
(R/'cleanup.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
