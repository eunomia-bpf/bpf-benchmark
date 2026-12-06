from pathlib import Path
import subprocess, time
R = Path('/workspaces/kprog-raw/aframe132')
while not (R / 'generation.rc').exists():
    time.sleep(2)
if (R / 'generation.rc').read_text().strip() == '0':
    with (R / 'load-next.log').open('x') as f:
        p = subprocess.run(['python3', str(R / 'load-next.py')], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
    (R / 'load-next.rc').write_text(str(p.returncode) + '\n')
else:
    with (R / 'worktree-drop.log').open('x') as f:
        p = subprocess.run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'drop', 'aframe132'], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
    (R / 'worktree-drop.rc').write_text(str(p.returncode) + '\n')
subprocess.run(['python3', str(R / 'finalize.py')], stdin=subprocess.DEVNULL, check=True)
