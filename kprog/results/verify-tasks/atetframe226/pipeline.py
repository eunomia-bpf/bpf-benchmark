from pathlib import Path
import subprocess,time,json,gzip,traceback,datetime
R=Path('/workspaces/kprog-raw/atetframe226')
relay=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay')
def state(value,**kw):
 (R/'pipeline-state.json').write_text(json.dumps(dict(state=value,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw),indent=2)+'\n')
try:
 state('load-queued')
 deadline=time.time()+1700
 archive=R/'atetframe226-001-result.tar.gz'
 while not archive.exists():
  assert time.time()<deadline,'ordinary-load collection deadline; retain existing reservation'
  rc=relay/'res/atetframe226-1.rc'
  assert not rc.exists() or rc.read_text().strip()=='0','relay launch failed; inspect existing request before any retry'
  time.sleep(5)
 p=subprocess.run(['python3',str(R/'collect.py')],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (R/'collect.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-1200:]
 records=json.loads((R/'load-results.json').read_text());record=records[0]
 text=gzip.open(record['log'],'rt',errors='replace').read()
 if record['status']=='refused' and ('processed 16777217 insns' in text or 'too many states' in text):
  req=relay/'req/atetframe226-2.sh';assert not req.exists() and not (relay/'done'/req.name).exists()
  req.write_text('# host: spark1\nset -eu\nD=/home/yunwei37/kprog-verify/atetframe226\ncurl -fsS http://10.42.1.21:47226/diagnose.py -o "$D/diagnose.py" < /dev/null\nsetsid nohup python3 "$D/diagnose.py" > "$D/diagnostic-worker.log" 2>&1 < /dev/null &\necho $! > "$D/diagnostic-worker.pid"\ncat "$D/diagnostic-worker.pid" < /dev/null\n')
  state('diagnostic-queued',verdict=record['status'],relay_request=str(req))
 else:state('complete',verdict=record['status'],next_step='land retained candidate on acceptance; record instruction cause on refusal')
 (R/'pipeline.done').write_text(record['status']+'\n')
except BaseException as e:
 state('error',detail=str(e));(R/'pipeline.error').write_text(traceback.format_exc());raise
