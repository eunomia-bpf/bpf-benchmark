import datetime,json,os,signal,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-amaploops/trip-bound')
try:
 while Path('/proc/158774').exists():time.sleep(5)
finally:
 p=Path('/proc/151842/cmdline')
 if p.exists() and b'cxa-arg34/verify-serial.py' in p.read_bytes():
  os.kill(151842,signal.SIGCONT)
  (raw/'resumed-argument-generation.json').write_text(json.dumps(dict(pid=151842,time=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
