from pathlib import Path
import time,subprocess,sys,datetime
R=Path('/workspaces/kprog-raw/agenerr89')
end=time.monotonic()+900
while not (R/'agenerr89-diagnostic-result.tar.gz').exists():
 if time.monotonic()>end:
  (R/'collect.timeout').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n');sys.exit(2)
 time.sleep(3)
with (R/'postprocess.log').open('xb') as f:
 rc=subprocess.run([sys.executable,str(R/'postprocess.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
(R/'postprocess.rc').write_text(str(rc)+'\n')
sys.exit(rc)
