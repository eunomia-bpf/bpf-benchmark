# host: spark1
set -eu
python3 - <<'PY2'
from pathlib import Path
D=Path('/home/yunwei37/kprog-verify/agenerr130')
print('LOAD DRIVER'); print((D/'load.py').read_text()[:11000])
print('GUEST LOG'); print((D/'agenerr130-000-guest.log').read_text(errors='replace')[-2500:])
for p in [D/'ws/kprog-raw/agenerr130/agenerr130-000-verdicts']:
 print('RESULT FILES', [(x.name,x.stat().st_size,x.stat().st_uid) for x in p.iterdir()])
 for x in p.glob('*.json'):
  if 'post-xKDiTz' in x.name:print('VERDICT',x.name,x.read_text()[:1800])
PY2
