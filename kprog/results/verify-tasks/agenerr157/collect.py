from pathlib import Path
import subprocess,time,json,os,signal
r=Path('/workspaces/kprog-raw/agenerr157')
(r/'pipeline-state.json').write_text(json.dumps(dict(stage='diagnostic-queued',pid=os.getpid()))+'\n')
deadline=time.monotonic()+1800
while not (r/'agenerr157-diagnostic-result.tar.gz').exists():
 if time.monotonic()>deadline:
  (r/'pipeline-state.json').write_text(json.dumps(dict(stage='diagnostic-not-uploaded',pid=os.getpid()))+'\n')
  raise SystemExit(2)
 time.sleep(3)
subprocess.run(['python3',str(r/'analyze.py')],stdin=subprocess.DEVNULL,check=True)
with (r/'diagnostic-vlog.txt').open('w') as out:
 for p in (r/'diagnostic').glob('*.log.gz'):
  if p.name=='full-state.log.gz':continue
  subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(p)],stdin=subprocess.DEVNULL,stdout=out,check=True)
(r/'pipeline-state.json').write_text(json.dumps(dict(stage='diagnostic-analyzed',pid=os.getpid()))+'\n')
pid=int((r/'server.pid').read_text());os.kill(pid,signal.SIGTERM)
(r/'server-stopped.json').write_text(json.dumps(dict(pid=pid,time=time.time()))+'\n')
