from pathlib import Path
import os,signal,subprocess,time
R=Path('/workspaces/kprog-raw/atetframe302')
for _ in range(720):
 if (R/'atetframe302-diagnostic-result.tar.gz').is_file():break
 time.sleep(5)
else:
 (R/'analysis.rc').write_text('124\n');raise SystemExit('diagnostic archive pending after one hour')
p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL)
(R/'analysis.rc').write_text(str(p.returncode)+'\n')
if p.returncode==0:
 with (R/'diagnostic-vlog.txt').open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(R/'diagnostic-tail.log')],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 os.kill(int((R/'server.pid').read_text()),signal.SIGTERM)
raise SystemExit(p.returncode)
