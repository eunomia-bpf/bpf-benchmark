# host: spark1
python3 - <<'REMOTE'
from pathlib import Path
import json
r=Path('/home/yunwei37/kprog-verify/atetframe181')
print('directory_present',r.exists())
for name in ['diagnose.py','driver.pid','driver.log','guest.pid','identity.json','existing-diagnostic.json','failure.txt','atetframe181-diagnostic-result.tar.gz']:
 p=r/name
 print(name, 'present' if p.exists() else 'absent',p.stat().st_size if p.exists() else 0)
 if p.exists() and name in ['driver.pid','driver.log','guest.pid','identity.json','existing-diagnostic.json','failure.txt']:
  print(p.read_text(errors='replace')[-3500:])
REMOTE
