from pathlib import Path
import time,subprocess,os,json,traceback
R=Path('/workspaces/kprog-raw/atetframe222');start=time.time()
(R/'collector-state.json').write_text(json.dumps(dict(state='capture-dispatched',pid=os.getpid()))+'\n')
try:
 while not (R/'atetframe222-001-result.tar.gz').exists():
  if time.time()-start>1800:raise RuntimeError('Diagnostic result pending after 30 minutes; inspect relay and Spark worker.log before further actions')
  time.sleep(5)
 with (R/'analysis.log').open('wb') as f:
  p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 (R/'analysis.rc').write_text(str(p.returncode)+'\n')
 assert p.returncode==0,'Diagnostic analysis needs inspection; no additional load authorized by this driver'
 (R/'collector-state.json').write_text(json.dumps(dict(state='diagnostic-analyzed',pid=os.getpid()))+'\n')
except Exception:
 (R/'collector.error').write_text(traceback.format_exc())
 (R/'collector-state.json').write_text(json.dumps(dict(state='needs-continuation',pid=os.getpid()))+'\n')
