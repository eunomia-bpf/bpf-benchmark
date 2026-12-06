# host: spark1
python3 - <<'REMOTE'
from pathlib import Path
import subprocess
R=Path('/home/yunwei37/kprog-verify/arange115')
for n in ['guest.pid','done']:
 p=R/n;print(n,p.read_text().strip() if p.exists() else 'pending')
p=R/'guest.pid'
if p.exists():
 q=subprocess.run(['ps','-o','pid,etimes,stat,rss,args','-p',p.read_text().strip()],capture_output=True,text=True);print(q.stdout[:800])
for n in ['driver.log','guest.log']:
 p=R/n
 if p.exists():
  with p.open('rb') as f:f.seek(max(0,p.stat().st_size-1500));print(n,'bytes',p.stat().st_size,f.read().decode(errors='replace')[-1000:])
print('capture_bytes',(R/'full-state.log').stat().st_size if (R/'full-state.log').exists() else 0)
REMOTE
