# host: spark1
r=/home/yunwei37/kprog-verify/aframe115-diagnostic
python3 - <<'INNER'
from pathlib import Path
import json,os
r=Path('/home/yunwei37/kprog-verify/aframe115-diagnostic')
for name in ('driver.pid','guest.pid','done'):
 p=r/name;print(name,p.read_text().strip() if p.exists() else 'pending')
for name in ('driver.log','guest.log','full-state.log','full-state.log.gz'):
 p=r/name;print(name,p.stat().st_size if p.exists() else 'pending')
p=r/'driver.log';print('driver_tail',p.read_text(errors='replace')[-1200:] if p.exists() else '')
INNER
