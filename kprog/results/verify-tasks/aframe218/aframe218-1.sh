# host: spark1
set -eu
python3 - <<'REMOTE'
from pathlib import Path
import subprocess
p=Path('/home/yunwei37/kprog-verify/aframe206')
print('directory_exists',p.exists())
if p.exists():
 print('files',[(f.name,f.stat().st_size) for f in p.iterdir() if f.is_file()])
 for name in ['worker.log','worker.pid','guest.pid','worker.done']:
  q=p/name;print(name,q.read_text(errors='replace')[-1800:] if q.exists() else 'absent')
print(subprocess.run(['pgrep','-af','aframe206'],capture_output=True,text=True).stdout[:2000])
REMOTE
