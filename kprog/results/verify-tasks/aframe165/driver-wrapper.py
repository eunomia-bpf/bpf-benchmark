from pathlib import Path
import runpy,traceback
try:runpy.run_path('/workspaces/kprog-raw/aframe165/driver.py',run_name='__main__')
except BaseException:
 Path('/workspaces/kprog-raw/aframe165/pipeline-error.txt').write_text(traceback.format_exc());raise
