from pathlib import Path
import time,subprocess,datetime,json
r=Path('/workspaces/kprog-raw/agenerr56')
while not (r/'analysis.done').exists():time.sleep(3)
with (r/'measure.log').open('x') as f:
 p=subprocess.run(['python3',str(r/'measure.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
(r/'measure.done').write_text(str(p.returncode)+'\n')
