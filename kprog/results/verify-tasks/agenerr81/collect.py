from pathlib import Path
import subprocess,time,datetime,os,signal
R=Path('/workspaces/kprog-raw/agenerr81');deadline=time.monotonic()+1200
while not (R/'agenerr81-diagnostic-result.tar.gz').exists():
 if time.monotonic()>deadline:
  (R/'collection-timeout.txt').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n');raise SystemExit(2)
 time.sleep(5)
rc=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL).returncode
(R/'analysis.exit').write_text(str(rc)+'\n')
if rc==0:
 (R/'analysis.done').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
 os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
