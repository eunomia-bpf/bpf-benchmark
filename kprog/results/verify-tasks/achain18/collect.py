from pathlib import Path
import json,tarfile,hashlib,subprocess
r=Path('/workspaces/kprog-raw/achain18')
a=r/'achain18-diagnostic-result.tar.gz'
if not a.exists():
 print('diagnostic pending');raise SystemExit(3)
with tarfile.open(a) as t:
 m=t.getmember('identity.json');assert m.isfile()
 identity=json.load(t.extractfile(m))
assert identity['source_commit']=='19d88126e5a2a218780ee4fbb67c140595a1bba1'
assert identity['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
p=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
assert identity['verify_b_sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
subprocess.run(['python3',str(r/'analyze.py')],check=True,stdin=subprocess.DEVNULL)
