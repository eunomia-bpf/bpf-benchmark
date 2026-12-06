from pathlib import Path
import subprocess,time,traceback
r=Path('/workspaces/kprog-raw/agenerr75')
try:
 while not (r/'agenerr75-diagnostic-result.tar.gz').exists(): time.sleep(3)
 p=subprocess.run(['python3',str(r/'postprocess.py')],stdin=subprocess.DEVNULL)
 (r/'postprocess.exit').write_text(str(p.returncode)+'\n')
except BaseException:
 (r/'postprocess.error').write_text(traceback.format_exc());raise
