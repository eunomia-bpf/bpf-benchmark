import runpy,shutil,sys
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-atetframe75')
original=shutil.rmtree
def keep_generation(path,*a,**kw):
    path=Path(path)
    if path.name.endswith('post-BZEDvA') and (path/'generated').exists():
        return
    return original(path,*a,**kw)
shutil.rmtree=keep_generation
sys.argv=[str(root/'kprog/verify/gen.py'),'/workspaces/kprog-raw/atetframe75/requests.tsv','/workspaces/kprog-raw/atetframe77/gen','/var/tmp/kprog-tmp/atetframe77/gen','1']
runpy.run_path(sys.argv[0],run_name='__main__')
