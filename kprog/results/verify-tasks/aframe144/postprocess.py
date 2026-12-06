from pathlib import Path
import subprocess,time
R=Path('/workspaces/kprog-raw/aframe144')
end=time.monotonic()+1800
while not (R/'aframe144-diagnostic-result.tar.gz').exists():
 if time.monotonic()>end:
  (R/'postprocess.timeout').write_text('Archive pending; run analyze.py when upload completes.\n');raise SystemExit(1)
 time.sleep(5)
p=subprocess.run(['python3',str(R/'analyze.py')],stdin=subprocess.DEVNULL)
(R/'postprocess.rc').write_text(str(p.returncode)+'\n')
raise SystemExit(p.returncode)
