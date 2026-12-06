from pathlib import Path
import datetime,json,os,subprocess,time,traceback
R=Path('/workspaces/kprog-raw/atetframe224')
P=Path('/workspaces/kprog-raw/atetframe222')
S=Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/res')
start=time.time();deadline=start+1800

def state(value,**kw):
 (R/'collector-state.json').write_text(json.dumps(dict(state=value,pid=os.getpid(),deadline_utc=datetime.datetime.fromtimestamp(deadline,datetime.timezone.utc).isoformat(),**kw),indent=2)+'\n')

try:
 state('collection-pending')
 while not (P/'atetframe222-001-result.tar.gz').exists():
  for n in ['atetframe224-1.rc','atetframe224-1.out','atetframe224-2.rc','atetframe224-2.out']:
   f=S/n
   if f.exists() and not (R/n).exists(): (R/n).write_bytes(f.read_bytes())
  rc=S/'atetframe224-2.rc'
  if rc.exists():
   code=int(rc.read_text())
   if code: raise RuntimeError('Collection relay exit '+str(code)+'; inspect preserved response; no additional diagnostic load scheduled')
   state('worker-inspection-complete-archive-pending',response=str(S/'atetframe224-2.out'))
  if time.time()>=deadline: raise RuntimeError('Archive missing at collection deadline; inspect worker state before continuation')
  time.sleep(5)
 if not (P/'analysis.done').exists():
  with (R/'analysis.log').open('xb') as log:
   p=subprocess.run(['python3',str(P/'analyze.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
  (R/'analysis.rc').write_text(str(p.returncode)+'\n')
  if p.returncode: raise RuntimeError('Analysis exit '+str(p.returncode)+'; repair only missing analysis step')
 for name in ['diagnostic-summary.json','instruction-counts.json','vlog.txt']:
  (R/name).write_bytes((P/name).read_bytes())
 for n in ['atetframe224-1.rc','atetframe224-1.out','atetframe224-2.rc','atetframe224-2.out']:
  f=S/n
  if f.exists(): (R/n).write_bytes(f.read_bytes())
 state('diagnostic-analyzed',summary=str(R/'diagnostic-summary.json'))
except Exception:
 (R/'collector.error').write_text(traceback.format_exc());state('needs-continuation')
