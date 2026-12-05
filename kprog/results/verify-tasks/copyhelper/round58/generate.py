import runpy,sys,shutil
from pathlib import Path
root='/var/tmp/kprog-worktrees/kprog-copyhelper58';scratch='/var/tmp/kprog-tmp/copyhelper58/x86'
original=shutil.rmtree
def retain(path,*a,**kw):
 if str(path).startswith(scratch):return
 return original(path,*a,**kw)
shutil.rmtree=retain
sys.path.insert(0,root+'/kprog/verify');sys.argv=[root+'/kprog/verify/gen.py','/workspaces/kprog-raw/copyhelper58/x86-requests.tsv','/workspaces/kprog-raw/copyhelper58/gen-x86',scratch,'2']
runpy.run_path(sys.argv[0],run_name='__main__')
