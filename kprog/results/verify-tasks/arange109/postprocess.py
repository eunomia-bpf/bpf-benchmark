from pathlib import Path
import subprocess,time
R=Path('/workspaces/kprog-raw/arange109')
for _ in range(720):
 if (R/'arange109-diagnostic-result.tar.gz').is_file():
  p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL)
  (R/'analysis-exit.txt').write_text(str(p.returncode)+'\n')
  raise SystemExit(p.returncode)
 time.sleep(5)
(R/'analysis-exit.txt').write_text('upload-pending\n')
