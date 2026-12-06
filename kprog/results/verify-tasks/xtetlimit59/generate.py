import shutil,runpy,sys
from pathlib import Path
original=shutil.rmtree
def retain(path,*a,**kw):
 p=Path(path)
 if str(p).startswith('/var/tmp/kprog-tmp/xtetlimit59') and list(p.glob('generated/*.packed.mir')): return
 return original(path,*a,**kw)
shutil.rmtree=retain
sys.argv=['kprog/verify/gen.py','/workspaces/kprog-raw/xtetlimit59/requests.tsv','/workspaces/kprog-raw/xtetlimit59/gen','/var/tmp/kprog-tmp/xtetlimit59/generate','1']
runpy.run_path('kprog/verify/gen.py',run_name='__main__')
