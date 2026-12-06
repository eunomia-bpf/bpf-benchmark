from pathlib import Path
import json,subprocess,sys
R=Path('/workspaces/kprog-raw/arange141')
assert (R/'pipeline.done').exists(), 'generation and comparison still running'
assert (R/'generation-exit.txt').read_text().strip()=='0'
assert (R/'comparison-exit.txt').read_text().strip()=='0'
assert not (R/'schedule.done').exists(), 'already prepared; inspect jobs and claims without repeating'
subprocess.run(['python3',str(R/'prepare.py')],check=True,stdin=subprocess.DEVNULL)
jobs=json.loads((R/'jobs.json').read_text())
if not jobs:
 print('No first loads eligible; inspect retained verdicts and frames.');sys.exit(0)
with (R/'load-server.log').open('xb') as log:
 p=subprocess.Popen(['setsid','nohup','python3',str(R/'load-server.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
(R/'load-server.pid').write_text(str(p.pid)+'\n')
for h in sorted({j['host'] for j in jobs}):
 target=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req')/f'arange141-{h+10}.sh'
 assert not target.exists()
 text=f"""# host: spark{h}
set -eu
mkdir -p /home/yunwei37/kprog-verify/arange141-load
curl -fsS http://10.42.1.20:19841/load.py -o /home/yunwei37/kprog-verify/arange141-load/load.py < /dev/null
python3 -m py_compile /home/yunwei37/kprog-verify/arange141-load/load.py < /dev/null
setsid nohup python3 /home/yunwei37/kprog-verify/arange141-load/load.py {h} > /home/yunwei37/kprog-verify/arange141-load/worker.log 2>&1 < /dev/null &
echo $! > /home/yunwei37/kprog-verify/arange141-load/worker.pid
cat /home/yunwei37/kprog-verify/arange141-load/worker.pid < /dev/null
"""
 subprocess.run(['bash','-n'],input=text,text=True,check=True)
 target.write_text(text)
 print('queued','spark'+str(h))
print('server',p.pid)
