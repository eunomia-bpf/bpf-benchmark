import sys,runpy,shutil
from pathlib import Path
real=shutil.rmtree
def keep(path,*a,**kw):
 if (Path(path)/'generated/trusted_x86.bounds-input.bc').exists():return
 return real(path,*a,**kw)
shutil.rmtree=keep
sys.argv=['gen.py','/workspaces/kprog-raw/xhelparg14/core.tsv','/workspaces/kprog-raw/xhelparg14/round6/gen','/var/tmp/kprog-tmp/xhelparg14/round6','2']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-xhelparg14/kprog/verify/gen.py',run_name='__main__')
