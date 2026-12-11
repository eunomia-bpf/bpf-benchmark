import gzip,hashlib,json,os,pathlib,runpy,shutil,subprocess,sys
raw=pathlib.Path('/workspaces/kprog-raw/cxa-recover8');scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-u32copy8')
work=pathlib.Path('/var/tmp/kprog-worktrees/kprog-cxa-u32copy8')
commit=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
original=shutil.rmtree

def retain_inputs(path,*args,**kwargs):
    directory=pathlib.Path(path)
    generated=directory/'generated'
    if generated.is_dir():
        cached=scratch/'cache'/directory.name;cached.mkdir(parents=True,exist_ok=True)
        archived=raw/'compiler-captures'/directory.name;archived.mkdir(parents=True,exist_ok=True)
        for item in generated.iterdir():
            if item.name.endswith('.before.mir')or item.name.endswith('.shaped.mir'):
                target=cached/item.name;shutil.copyfile(item,target)
                archive=archived/(item.name+'.gz')
                if not archive.exists():
                    with item.open('rb')as source,gzip.open(archive,'xb',compresslevel=3)as output:shutil.copyfileobj(source,output)
                    with archive.open('rb')as stream:os.fsync(stream.fileno())
                    record=dict(source_commit=commit,program=directory.name,input=str(target),capture=str(archive),bytes=item.stat().st_size,sha256=hashlib.sha256(item.read_bytes()).hexdigest())
                    with(raw/'compiler-captures.jsonl').open('a')as stream:stream.write(json.dumps(record)+'\n');stream.flush();os.fsync(stream.fileno())
    return original(path,*args,**kwargs)

shutil.rmtree=retain_inputs
os.environ['ARCH']='arm64';os.environ['KERNEL_BTF']='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux'
sys.argv=['gen.py',str(raw/'frame-family.tsv'),str(raw/'gen-frame'),str(scratch/'gen'),'1']
runpy.run_path(str(work/'kprog/verify/gen.py'),run_name='__main__')
