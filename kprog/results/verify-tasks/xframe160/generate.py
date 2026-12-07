import runpy,shutil,sys
from pathlib import Path
scratch=Path('/var/tmp/kprog-tmp/xframe160/generation')
remove=shutil.rmtree
seen=set()
def retain(path,*a,**kw):
 p=Path(path)
 if p.parent==scratch:
  if str(p) in seen and (p/'generated/trusted_x86.bpf.o').exists():return
  seen.add(str(p))
 return remove(path,*a,**kw)
shutil.rmtree=retain
sys.argv=['gen.py','/workspaces/kprog-raw/xframe160/pilot.tsv','/workspaces/kprog-raw/xframe160/gen',str(scratch),'1']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-xframe160/kprog/verify/gen.py',run_name='__main__')
