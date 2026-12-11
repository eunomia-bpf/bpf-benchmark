import json,subprocess,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-recover8')
work=Path('/var/tmp/kprog-worktrees/kprog-cxa-u32copy8')
registration=Path('/workspaces/repository/.git/worktrees/kprog-cxa-u32copy8')
born=1797006469.919852
deadline=born+10200
(raw/'ttl-state.json').write_text(json.dumps(dict(worktree=str(work),cleanup_at=deadline,status='scheduled'),indent=2))
while time.time()<deadline:time.sleep(min(30,deadline-time.time()))
marker=registration/'commondir'
if work.exists()and marker.exists()and marker.stat().st_mtime==born:
    with(raw/'ttl-drop.log').open('x')as log:
        rc=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','drop','cxa-u32copy8'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
    (raw/'ttl-state.json').write_text(json.dumps(dict(worktree=str(work),status='saved and dropped'if rc==0 else'drop failed',exit=rc),indent=2))
    raise SystemExit(rc)
(raw/'ttl-state.json').write_text(json.dumps(dict(worktree=str(work),status='original registration already removed'),indent=2))
