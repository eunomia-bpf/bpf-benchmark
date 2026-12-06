# host: spark1
set -eu
D=/home/yunwei37/kprog-verify/aframe219
mkdir -p "$D"
python3 - <<'CHECK'
from pathlib import Path
import subprocess,sys
p=Path('/home/yunwei37/kprog-verify/aframe219')
for name in ['aframe219-000-result.tar.gz','aframe219-000-guest.log','worker.done']:
 q=p/name
 if q.exists():
  print('existing_evidence',name,q.stat().st_size)
  sys.exit(3)
workers=subprocess.run(['pgrep','-af','python3 /home/yunwei37/kprog-verify/aframe219/load.py'],capture_output=True,text=True)
if workers.returncode==0:
 print('existing_worker',workers.stdout.strip());sys.exit(3)
if workers.returncode!=1:raise RuntimeError(workers.stderr)
print('no_existing_worker_guest_log_or_archive')
CHECK
curl -fsS --connect-timeout 10 http://10.42.1.20:20219/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
printf 'worker_pid '
cat "$D/worker.pid" < /dev/null
