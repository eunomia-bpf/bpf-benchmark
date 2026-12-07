import os,time,subprocess,json
from pathlib import Path
raw=Path('/workspaces/kprog-raw/vfhist8');pid=933172
while Path(f'/proc/{pid}').exists():
 state=Path(f'/proc/{pid}/stat').read_text().split()[2]
 if state=='Z':break
 time.sleep(2)
print('generation process finished',flush=True)
p=subprocess.run(['python3',str(raw/'complete.py')],stdin=subprocess.DEVNULL)
print('completion driver exit',p.returncode,flush=True)
