import gzip,hashlib,json,os,pathlib,runpy,shutil,subprocess,sys
raw=pathlib.Path('/workspaces/kprog-raw/cxa-frame17/tag-live-once');scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-frame17/tag-live-once');work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-frame17')
commit=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip();remove=shutil.rmtree

def retain(path,*args,**kwargs):
 directory=pathlib.Path(path);generated=directory/'generated'
 if generated.is_dir():
  for p in generated.iterdir():
   if p.name.endswith(('.before.mir','.ordered.mir')):
    cached=scratch/'cache'/directory.name/p.name;cached.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,cached)
    archive=raw/'compiler-captures'/directory.name/(p.name+'.gz');archive.parent.mkdir(parents=True,exist_ok=True)
    with p.open('rb')as source,gzip.open(archive,'xb',compresslevel=3)as target:shutil.copyfileobj(source,target)
    with archive.open('rb')as stream:os.fsync(stream.fileno())
    with(raw/'captures.jsonl').open('a')as stream:stream.write(json.dumps(dict(source_commit=commit,program=directory.name,input=str(cached),capture=str(archive),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))+'\n');stream.flush();os.fsync(stream.fileno())
 return remove(path,*args,**kwargs)
shutil.rmtree=retain
sys.argv=['gen.py',str(raw/'requests.tsv'),str(raw/'gen'),str(scratch/'gen'),'1'];runpy.run_path(str(work/'kprog/verify/gen.py'),run_name='__main__')
