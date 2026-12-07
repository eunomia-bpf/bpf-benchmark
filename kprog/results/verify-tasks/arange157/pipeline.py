from pathlib import Path
import json,subprocess,time,traceback
R=Path('/workspaces/kprog-raw/arange157');S=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/arange157-1.sh')
def run(name):
 with (R/(name+'-pipeline.log')).open('xb') as f:
  p=subprocess.run(['python3',str(R/(name+'.py'))],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 assert p.returncode==0,name
try:
 assert (R/'generation2.rc').exists(), 'generation still running'
 assert (R/'generation2.rc').read_text().strip()=='0','generation exit'
 run('compare');run('prepare');jobs=json.loads((R/'jobs.json').read_text())
 if jobs:
  with (R/'load-server.log').open('xb') as f:
   p=subprocess.Popen(['setsid','nohup','python3',str(R/'load-server.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  (R/'load-server.pid').write_text(str(p.pid)+'\n')
  for host in sorted(set(j['host'] for j in jobs)):
   request=S.with_name('arange157-'+str(host+1)+'.sh')
   script=f'''# host: spark{host}
set -eu
D=/home/yunwei37/kprog-verify/arange157-load
mkdir -p "$D"
test ! -e "$D/worker.pid"
curl --fail --silent --show-error http://10.42.1.20:19957/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" {host} > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
cat "$D/worker.pid" < /dev/null
'''
   assert not request.exists(),'relay request exists';request.write_text(script)
 (R/'pipeline.ready').write_text(json.dumps(dict(jobs=len(jobs),request=str(S) if jobs else None))+'\n')
except Exception:
 (R/'pipeline.error').write_text(traceback.format_exc());raise
