from pathlib import Path
import subprocess,json,time,traceback
R=Path('/workspaces/kprog-raw/arange164/typed');D=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req')
def state(**kw):(R/'pipeline-state.json').write_text(json.dumps(kw,indent=2)+'\n')
try:
 state(stage='generation',pid=__import__('os').getpid())
 while not (R/'generation.rc').exists():time.sleep(5)
 for n in ['analyze.py','compare.py','prepare.py']:
  state(stage=n)
  subprocess.run(['python3',str(R/n)],stdin=subprocess.DEVNULL,check=True)
 jobs=json.loads((R/'jobs.json').read_text())
 for host in sorted({j['host'] for j in jobs}):
  script=f'''# host: spark{host}
set -eu
D=/home/yunwei37/kprog-verify/arange164-load
mkdir -p "$D"
test ! -e "$D/worker.pid"
curl --fail --silent --show-error http://10.42.1.20:19965/load.py -o "$D/load.py" < /dev/null
setsid nohup python3 "$D/load.py" {host} > "$D/worker.log" 2>&1 < /dev/null &
echo $! > "$D/worker.pid"
cat "$D/worker.pid" < /dev/null
'''
  p=D/f'arange164-{host}.sh';tmp=p.with_suffix('.tmp');tmp.write_text(script);tmp.rename(p)
 state(stage='loads-submitted',jobs=jobs,port=19965)
except Exception:
 state(stage='error',traceback=traceback.format_exc());raise
