from pathlib import Path
import subprocess,time,urllib.request,json
R=Path('/workspaces/kprog-raw/aframe180');relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req')
for name,args in [('server',['python3',str(R/'server.py')]),('driver',['python3',str(R/'driver.py')]),('generate',['bash',str(R/'generate.sh')]),('cleanup-guard',['python3',str(R/'cleanup-guard.py')])]:
 assert not (R/(name+'.pid')).exists(),name
 with (R/(name+'.log')).open('ab') as log:
  p=subprocess.Popen(['setsid','nohup',*args],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
 (R/(name+'.pid')).write_text(str(p.pid)+'\n')
 print(name,p.pid,flush=True)
for attempt in range(20):
 try:
  assert json.loads(urllib.request.urlopen('http://127.0.0.1:20180/jobs.json',timeout=2).read())==[];break
 except Exception:
  if attempt==19:raise
  time.sleep(.1)
for host in (1,2):
 text=f'''# host: spark{host}
set -eu
D=/home/yunwei37/kprog-verify/aframe180
mkdir -p "$D"
curl -fsS http://10.42.1.21:20180/load.py -o "$D/load.py" < /dev/null
if [ ! -e "$D/worker.pid" ]; then
 setsid nohup timeout --kill-after=15s 14400s python3 "$D/load.py" {host} > "$D/worker.log" 2>&1 < /dev/null &
 echo $! > "$D/worker.pid"
fi
printf 'worker_pid='; cat "$D/worker.pid" < /dev/null
hostname < /dev/null
'''
 p=relay/f'aframe180-{host:03d}.sh';assert not p.exists();tmp=relay/f'.aframe180-{host:03d}.tmp';tmp.write_text(text);tmp.rename(p)
print('relay requests staged for spark1 and spark2',flush=True)
