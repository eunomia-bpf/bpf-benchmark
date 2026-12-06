from pathlib import Path
import subprocess,time,traceback,os,signal
R=Path('/workspaces/kprog-raw/aframe233');deadline=time.monotonic()+1800
try:
 while not (R/'aframe233-diagnostic-result.tar.gz').exists():
  if time.monotonic()>deadline:raise TimeoutError('Diagnostic upload pending; read relay aframe233-1 and remote worker.log before collection; do not dispatch again')
  time.sleep(5)
 p=subprocess.run(['python3',str(R/'analyze.py')],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (R/'analysis.log').write_text(p.stdout+p.stderr);p.check_returncode();(R/'analysis.done').write_text('complete\n')
except Exception:(R/'collection-error.txt').write_text(traceback.format_exc())
finally:
 if (R/'analysis.done').exists():
  try:os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
  except ProcessLookupError:pass
