# host: spark1
python3 - <<'INNER'
from pathlib import Path
import os
r=Path('/home/yunwei37/kprog-verify/aframe115-diagnostic')
for n in ('driver.pid','guest.pid','done'):
 p=r/n;print(n,p.read_text().strip() if p.exists() else 'pending')
for n in ('driver.log','guest.log','full-state.log','full-state.log.gz'):
 p=r/n;print(n,p.stat().st_size if p.exists() else 'pending')
p=r/'driver.log';print('driver_tail',p.read_text(errors='replace')[-1200:] if p.exists() else '')
p=r/'guest.log';print('boot_tail',p.read_text(errors='replace')[-1000:] if p.exists() and p.stat().st_size<5000 else 'see retained guest log')
INNER
