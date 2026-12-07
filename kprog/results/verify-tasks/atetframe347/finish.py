from pathlib import Path
import time,subprocess,runpy,traceback
R=Path('/workspaces/kprog-raw/atetframe347')
state='completion pending'
try:
 deadline=time.time()+1800
 while not (R/'atetframe344-001-result.tar.gz').exists():
  if time.time()>deadline:raise TimeoutError('Result archive absent; inspect relay and Spark worker before resuming the existing claim.')
  time.sleep(3)
 with (R/'collect.log').open('w') as log:
  p=subprocess.run(['python3',str(R/'collect.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError('collect exit '+str(p.returncode))
 state='first invocation result indexed; exact next production step recorded'
except Exception:
 (R/'completion-error.txt').write_text(traceback.format_exc());state='pipeline stopped; inspect completion-error.txt and preserve the existing claim'
finally:
 runpy.run_path(str(R/'save.py'))['save'](state)
 (R/'completion.done').write_text('complete\n')
