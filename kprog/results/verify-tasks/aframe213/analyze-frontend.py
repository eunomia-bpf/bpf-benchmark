from pathlib import Path
import subprocess,time,os
raw=Path('/workspaces/kprog-raw/aframe213');bc=Path('/var/tmp/kprog-tmp/aframe213/candidate.bc')
for _ in range(300):
 if bc.exists():
  p=subprocess.run(['python3',str(raw/'candidate-allocations.py')],stdin=subprocess.DEVNULL)
  (raw/'candidate-allocations.rc').write_text(str(p.returncode)+'\n');break
 if (raw/'generation.rc').exists():
  (raw/'candidate-allocations.rc').write_text('frontend product absent\n');break
 time.sleep(2)
else:(raw/'candidate-allocations.rc').write_text('frontend product pending after 600 s\n')
