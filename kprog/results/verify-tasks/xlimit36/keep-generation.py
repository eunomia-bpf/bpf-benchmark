import runpy, shutil, sys, gzip
from pathlib import Path
original=shutil.rmtree
def remove(path,*args,**kw):
 p=Path(path)
 if str(p).startswith('/var/tmp/kprog-tmp/xlimit36/generate/') and p.exists():
  for source in p.glob('generated/*.mir'):
   target=Path('/var/tmp/kprog-tmp/xlimit36/frames')/source.name
   target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
  for source in p.glob('generated/*.bpf.c'):
   with source.open('rb') as src,gzip.open('/workspaces/kprog-raw/xlimit36/post-g3rXmG.bpf.c.gz','wb') as dst:shutil.copyfileobj(src,dst)
 return original(path,*args,**kw)
shutil.rmtree=remove
runpy.run_path('/var/tmp/kprog-worktrees/kprog-xlimit36/kprog/verify/gen.py',run_name='__main__')
