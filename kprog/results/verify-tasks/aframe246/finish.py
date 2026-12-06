from pathlib import Path
import subprocess,time,json,traceback,os,signal
R=Path('/workspaces/kprog-raw/aframe246');deadline=time.monotonic()+1500;dispatched=False
try:
 while not (R/'generate.rc').exists():
  if time.monotonic()>deadline:raise TimeoutError('generation pending; read generate.rc')
  time.sleep(5)
 while True:
  p=subprocess.run(['python3',str(R/'stage.py')],capture_output=True,text=True,stdin=subprocess.DEVNULL)
  with (R/'stage.log').open('a') as f:f.write(p.stdout+p.stderr)
  p.check_returncode();rec=json.loads((R/'records.json').read_text())
  pending=any(v['status']=='claimed-for-first-load' for v in rec.values())
  if pending and not dispatched:
   req=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/aframe246-1.sh')
   script='# host: spark1\nset -eu\nD=/home/yunwei37/kprog-verify/aframe246\nmkdir -p "$D"\ncurl -fsS http://10.42.1.20:20246/load.py -o "$D/load.py" < /dev/null\nsetsid nohup python3 "$D/load.py" 1 > "$D/worker.log" 2>&1 < /dev/null &\necho $! > "$D/worker.pid"\ncat "$D/worker.pid" < /dev/null\n'
   assert not req.exists();tmp=req.with_suffix('.tmp');tmp.write_text(script);tmp.rename(req);dispatched=True;(R/'relay-dispatched.txt').write_text(str(req)+'\n')
  if rec and not pending:break
  if time.monotonic()>deadline:raise TimeoutError('Spark result pending; preserve reservation and collect aframe246-000-result.tar.gz using stage.py without redispatch')
  time.sleep(5)
 gain=any(v['status']=='accepted' and v.get('B') for v in rec.values());verb='land' if gain else 'drop'
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',verb,'aframe246'],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'worktree-removal.log').write_text(p.stdout+p.stderr);p.check_returncode()
 (R/'worktree-removed.txt').write_text(verb+'\n')
 if gain:(R/'landed.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd='/workspaces/repository',stdin=subprocess.DEVNULL).decode())
 (R/'finish.done').write_text('complete\n')
except Exception:(R/'finish-error.txt').write_text(traceback.format_exc())
finally:
 p=subprocess.run(['python3',str(R/'report.py')],capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'report-final.log').write_text(p.stdout+p.stderr)
 if (R/'finish.done').exists():
  try:os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
  except ProcessLookupError:pass
