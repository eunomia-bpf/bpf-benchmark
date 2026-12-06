from pathlib import Path
import subprocess, json, time, os, signal, traceback

R = Path('/workspaces/kprog-raw/aframe239')
relay = Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req')

def driver():
    p = subprocess.run(['python3', str(R/'driver.py')], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    with (R/'driver.log').open('a') as out:
        out.write(p.stdout+p.stderr)
    if p.returncode:
        raise RuntimeError('driver exit '+str(p.returncode))

try:
    while not (R/'all-generation.rc').exists():
        time.sleep(5)
    driver()
    with (R/'generation-worktree-drop.log').open('w') as out:
        subprocess.run(['bash', '/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh', 'drop', 'aframe239'], stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, check=True)
    jobs = json.loads((R/'jobs.json').read_text())
    (R/'schedule.done').write_text('complete\n')
    for host in sorted({j['host'] for j in jobs}):
        name = 'aframe239-'+str(host)+'.sh'
        p = relay/name
        if p.exists() or (relay.parent/'done'/name).exists():
            raise RuntimeError('relay already submitted '+name)
        text = '''# host: spark{host}
set -eu
D=/home/yunwei37/kprog-verify/aframe239
mkdir -p "$D"
python3 - <<'CHECK'
from pathlib import Path
import os,sys
p=Path('/home/yunwei37/kprog-verify/aframe239')
for f in p.iterdir():
 if f.name.endswith(('-guest.log','-result.tar.gz')) or f.name=='worker.done':
  print('existing_evidence',f.name);sys.exit(3)
f=p/'worker.pid'
if f.exists():
 try:os.kill(int(f.read_text()),0)
 except ProcessLookupError:pass
 else:print('existing_worker',f.read_text().strip());sys.exit(3)
print('first_worker')
CHECK
curl -fsS --connect-timeout 10 http://10.42.1.20:20239/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" {host} > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
printf 'worker_pid '
cat "$D/worker.pid" < /dev/null
'''.format(host=host)
        temp = R/name
        temp.write_text(text)
        os.replace(temp,p)
        print('submitted',name,flush=True)
    while jobs and not all(j.get('collected') for j in jobs):
        time.sleep(10)
        driver()
        jobs = json.loads((R/'jobs.json').read_text())
    (R/'pipeline.done').write_text('complete\n')
    os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
    print('all generated requests have recorded statuses',flush=True)
except Exception:
    (R/'pipeline.error').write_text(traceback.format_exc())
    raise
