import shutil,runpy,sys,os
from pathlib import Path
orig=shutil.rmtree
def retain(path,*a,**kw):
 p=Path(path)
 if str(p).startswith('/var/tmp/kprog-tmp/xtetlimit41') and list(p.glob('generated/*.packed.mir')): return
 return orig(path,*a,**kw)
shutil.rmtree=retain
sys.argv=['kprog/verify/gen.py','/workspaces/kprog-raw/xtetlimit41/requests.tsv','/workspaces/kprog-raw/xtetlimit41/baseline','/var/tmp/kprog-tmp/xtetlimit41/baseline','1']
runpy.run_path('kprog/verify/gen.py',run_name='__main__')
