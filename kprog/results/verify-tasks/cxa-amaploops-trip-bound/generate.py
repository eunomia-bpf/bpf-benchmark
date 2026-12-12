import gzip,pathlib,runpy,shutil,sys
raw=pathlib.Path('/workspaces/kprog-raw/cxa-amaploops/trip-bound');scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-amaploops/trip-bound');remove=shutil.rmtree

def retain(path,*args,**kwargs):
 directory=pathlib.Path(path);generated=directory/'generated'
 if generated.is_dir():
  for p in generated.iterdir():
   if p.name.endswith(('.before.mir','.ordered.mir')):
    cached=scratch/'cache'/directory.name/p.name;cached.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,cached)
    archive=raw/'compiler-captures'/directory.name/(p.name+'.gz');archive.parent.mkdir(parents=True,exist_ok=True)
    with p.open('rb')as source,gzip.open(archive,'wb',compresslevel=3)as target:shutil.copyfileobj(source,target)
 return remove(path,*args,**kwargs)
shutil.rmtree=retain
sys.argv=['gen.py',str(raw/'requests.tsv'),str(raw/'gen'),str(scratch/'gen'),'1'];runpy.run_path('/var/tmp/kprog-worktrees/kprog-cxa-amaploops/kprog/verify/gen.py',run_name='__main__')
