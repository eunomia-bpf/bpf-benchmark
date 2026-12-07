from pathlib import Path
import json,subprocess,time,os,signal,traceback,socket
R=Path('/workspaces/kprog-raw/aframe303');G=Path('/workspaces/kprog-raw/aframe302')
started=time.time(); server=None

def run(args):
 p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 with (R/'followthrough.log').open('a') as f:f.write(p.stdout)
 if p.returncode:raise RuntimeError(str(args[0])+' exit '+str(p.returncode))

def wait_for(path,seconds,process=None):
 deadline=time.time()+seconds
 while not path.exists():
  if process and not Path('/proc/'+str(process)).exists():raise RuntimeError('generation process ended before '+str(path))
  if time.time()>deadline:raise TimeoutError(str(path))
  time.sleep(10)

try:
 wait_for(G/'pipeline.done',3600,1420568)
 assert (G/'generation.rc').read_text().strip()=='0'
 assert (G/'new-frames.rc').read_text().strip()=='0'
 run(['python3',str(G/'check_generated.py')])
 run(['python3',str(R/'package.py')])
 if (R/'jobs.json').exists():
  address=subprocess.check_output(['hostname','-I'],stdin=subprocess.DEVNULL,text=True).split()[0]
  for name in ['load.py','relay-load.sh']:
   p=R/name;p.write_text(p.read_text().replace('10.42.1.20',address))
  server=subprocess.Popen(['python3',str(R/'server.py')],stdin=subprocess.DEVNULL,stdout=(R/'server.log').open('ab'),stderr=subprocess.STDOUT,start_new_session=True)
  (R/'server.pid').write_text(str(server.pid)+'\n')
  time.sleep(1)
  assert server.poll() is None,'transfer server failed'
  req=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/aframe303-001.sh')
  done=req.parent.parent/'done'/req.name;res=req.parent.parent/'res'/'aframe303-001.rc'
  assert not req.exists() and not done.exists() and not res.exists(),'relay request already exists'
  temp=req.with_suffix('.tmp');temp.write_bytes((R/'relay-load.sh').read_bytes());temp.rename(req)
  (R/'dispatch.json').write_text(json.dumps(dict(address=address,server_pid=server.pid,request=str(req),time=time.time()),indent=2)+'\n')
  wait_for(R/'aframe303-000-result.tar.gz',1800)
  run(['python3',str(R/'collect.py')])
  status='verdict recorded'
 else:status='comparison or claim reused/deferred'
 (R/'followthrough-result.json').write_text(json.dumps(dict(status=status,finished=time.time(),seconds=time.time()-started),indent=2)+'\n')
except BaseException:
 (R/'followthrough-error.txt').write_text(traceback.format_exc())
 raise
finally:
 if server and server.poll() is None:server.terminate();server.wait(timeout=10)
 (R/'followthrough.done').write_text('complete\n')
