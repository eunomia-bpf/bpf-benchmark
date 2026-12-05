from pathlib import Path
import subprocess,time,os,signal
r=Path('/workspaces/kprog-raw/aframe94')
while not (r/'aframe94-diagnostic-result.tar.gz').exists():time.sleep(5)
subprocess.run(['python3',str(r/'analyze.py')],check=True)
(r/'analysis.done').write_text('complete\n')
os.kill(int((r/'server.pid').read_text()),signal.SIGTERM)
