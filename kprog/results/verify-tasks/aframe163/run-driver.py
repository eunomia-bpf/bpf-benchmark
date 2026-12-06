from pathlib import Path
import subprocess,traceback
R=Path('/workspaces/kprog-raw/aframe163')
try:
 p=subprocess.run(['python3',str(R/'driver.py')],stdin=subprocess.DEVNULL)
 p.check_returncode()
except BaseException:
 (R/'pipeline-error.txt').write_text(traceback.format_exc())
 subprocess.run(['python3',str(R/'report.py'),'--commit'],stdin=subprocess.DEVNULL)
 raise
