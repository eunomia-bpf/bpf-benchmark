from pathlib import Path
import subprocess,time,os,signal,json,datetime
R=Path('/workspaces/kprog-raw/aframe141')
while not (R/'aframe141-diagnostic-result.tar.gz').exists():time.sleep(5)
p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL)
(R/'analysis.rc').write_text(str(p.returncode)+'\n')
p.check_returncode()
os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
print('analysis complete; transfer server stopped',flush=True)
