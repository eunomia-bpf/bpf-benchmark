from pathlib import Path
import time,subprocess,os,signal,traceback
R=Path('/workspaces/kprog-raw/atetframe186');deadline=time.time()+3600
try:
 while not (R/'atetframe186-diagnostic-result.tar.gz').exists():
  if time.time()>deadline:raise TimeoutError('Capture archive has not arrived; inspect Spark worker and relay')
  time.sleep(10)
 for name in ['analyze.py','finalize.py']:
  subprocess.run(['python3',str(R/name)],check=True,stdin=subprocess.DEVNULL)
except Exception:
 (R/'collector-error.txt').write_text(traceback.format_exc());raise
else:
 os.kill(int((R/'server.pid').read_text()),signal.SIGTERM);(R/'server.stopped').write_text('complete\n')
