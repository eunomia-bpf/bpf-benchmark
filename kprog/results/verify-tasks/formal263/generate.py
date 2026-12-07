import runpy,sys,shutil
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-formal263')
raw=Path('/workspaces/kprog-raw/formal263')
scratch=Path('/var/tmp/kprog-tmp/formal263/gen')
# Keep this task's newly generated intermediates until provenance analysis ends.
real=shutil.rmtree
def retain(path,*args,**kwargs):
    if Path(path).is_relative_to(scratch): return
    return real(path,*args,**kwargs)
shutil.rmtree=retain
sys.argv=[str(root/'kprog/verify/gen.py'),str(raw/'request.tsv'),str(raw/'gen'),str(scratch),'1']
runpy.run_path(sys.argv[0],run_name='__main__')
