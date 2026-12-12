"""Retain MIR for the corrected counted-copy representation."""
import gzip,pathlib,runpy,shutil,sys
raw=pathlib.Path('/workspaces/kprog-raw/cxa-count15');scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-count15-copy');work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-count15')
remove=shutil.rmtree
def retain(path,*args,**kwargs):
 directory=pathlib.Path(path);generated=directory/'generated'
 if generated.is_dir():
  for p in generated.iterdir():
   if p.name.endswith(('.before.mir','.ordered.mir')):
    cached=scratch/'cache'/directory.name/p.name;cached.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,cached)
    archive=raw/'copy-compiler-captures'/directory.name/(p.name+'.gz');archive.parent.mkdir(parents=True,exist_ok=True)
    with p.open('rb')as source,gzip.open(archive,'wb',compresslevel=3)as target:shutil.copyfileobj(source,target)
 return remove(path,*args,**kwargs)
shutil.rmtree=retain
sys.argv=['gen.py',str(raw/'copy-next.tsv'),str(raw/'gen-copy-next'),str(scratch/'gen'),'1'];runpy.run_path(str(work/'kprog/verify/gen.py'),run_name='__main__')
