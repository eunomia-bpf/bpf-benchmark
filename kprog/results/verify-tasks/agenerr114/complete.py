from pathlib import Path
import subprocess, time
R = Path('/workspaces/kprog-raw/agenerr114')
deadline = time.monotonic() + 1800
while not (R / 'pipeline.done').exists():
    if (R / 'pipeline.error').exists():
        raise RuntimeError((R / 'pipeline.error').read_text())
    if time.monotonic() > deadline:
        raise TimeoutError('Pipeline unfinished; retain candidate and inspect recorded PIDs before continuation')
    time.sleep(5)
subprocess.run(['python3', str(R / 'finalize.py')], stdin=subprocess.DEVNULL, check=True)
