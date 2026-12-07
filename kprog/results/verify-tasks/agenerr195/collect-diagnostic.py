from pathlib import Path
import time,subprocess,json,traceback,os,signal
R=Path('/workspaces/kprog-raw/agenerr195')
try:
 while not (R/'agenerr195-diagnostic-result.tar.gz').exists(): time.sleep(5)
 for name in ['analyze.py','analyze-heads.py']:
  with (R/(name+'.log')).open('w') as f: subprocess.run(['python3',str(R/name)],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
 (R/'diagnostic.done').write_text('complete\n')
except Exception:
 (R/'diagnostic.error').write_text(traceback.format_exc())
finally:
 try:
  subprocess.run(['python3',str(R/'receipt.py')],stdin=subprocess.DEVNULL,check=True)
 except Exception:
  (R/'receipt.error').write_text(traceback.format_exc())
 try: os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
 except ProcessLookupError: pass
