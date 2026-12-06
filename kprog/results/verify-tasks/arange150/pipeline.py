from pathlib import Path
import json,subprocess,time,os,traceback
R=Path('/workspaces/kprog-raw/arange150')
S=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/arange150-1.sh')
def run(name):
 with (R/(name+'-pipeline.log')).open('xb') as f:
  p=subprocess.run(['python3',str(R/(name+'.py'))],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 assert p.returncode==0,name
try:
 deadline=time.time()+2400
 while not (R/'generation-exit.txt').exists():
  if time.time()>deadline:raise RuntimeError('generation deadline; inspect the existing generation PID')
  time.sleep(10)
 assert (R/'generation-exit.txt').read_text().strip()=='0','generation exit'
 run('compare');run('prepare')
 jobs=json.loads((R/'jobs.json').read_text())
 if jobs:
  with (R/'load-server.log').open('xb') as f:
   p=subprocess.Popen(['setsid','nohup','python3',str(R/'load-server.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  (R/'load-server.pid').write_text(str(p.pid)+'\n')
  script='# host: spark1\nset -eu\nD=/home/yunwei37/kprog-verify/arange150-load\nmkdir -p "$D"\ntest ! -e "$D/worker.pid"\ncurl --fail --silent --show-error http://10.42.1.20:19850/load.py -o "$D/load.py" < /dev/null\nsetsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &\necho $! > "$D/worker.pid"\ncat "$D/worker.pid" < /dev/null\n'
  assert not S.exists(),'relay request already exists'
  S.write_text(script)
  (R/'pipeline-stage.txt').write_text('first-load relay queued; collection runs on each upload\n')
  while not all((R/(j['phase']+'-collect.done')).exists() for j in jobs):
   if time.time()>deadline:raise RuntimeError('collection deadline; inspect Spark worker and upload server')
   time.sleep(10)
  p.terminate();p.wait(timeout=20)
 (R/'pipeline.done').write_text('generation, comparison, first-load collection complete\n')
except Exception:
 (R/'pipeline.error').write_text(traceback.format_exc())
 raise
