import sys,runpy,shutil
from pathlib import Path
real=shutil.rmtree
root=Path('/var/tmp/kprog-tmp/xhelparg14/baseline11')
def keep(path,*a,**kw):
 if Path(path).parent==root and (Path(path)/'generated/trusted_x86.bpf.bounds-input.bc').exists(): return
 return real(path,*a,**kw)
shutil.rmtree=keep
sys.argv=['gen.py','/workspaces/kprog-raw/xhelparg14/baseline11/requests.tsv','/workspaces/kprog-raw/xhelparg14/baseline11/gen',str(root),'4']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-xhelparg14/kprog/verify/gen.py',run_name='__main__')
