# host: spark1
#!/bin/bash
python3 - <<'PY'
from pathlib import Path
import subprocess
p=Path('/home/yunwei37/kprog-verify/arange115')
for n in ['driver.pid','guest.pid','done','driver.log','guest.log']:
 f=p/n
 print(n, f.stat().st_size if f.exists() else 'missing')
 if f.exists() and n!='guest.log':print(f.read_text(errors='replace')[-1800:])
f=p/'full-state.log';print('capture_bytes',f.stat().st_size if f.exists() else 0)
PY
