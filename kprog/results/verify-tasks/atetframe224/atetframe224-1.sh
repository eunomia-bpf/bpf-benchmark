# host: spark1
set -eu
r=/home/yunwei37/kprog-verify/atetframe222
ps -p 2055386 -o pid,stat,etime,args < /dev/null || true
python3 - "$r" <<'PY'
from pathlib import Path
import sys
r=Path(sys.argv[1])
for name in ['worker.log','diagnostic-guest.log']:
 p=r/name
 if p.exists():
  print(name, 'bytes',p.stat().st_size)
  with p.open('rb') as f:
   f.seek(max(0,p.stat().st_size-3000));print(f.read().decode(errors='replace'))
for p in sorted(r.iterdir()):
 if p.name.endswith(('.tar.gz','.json','.pid')):print(p.name,p.stat().st_size)
PY
