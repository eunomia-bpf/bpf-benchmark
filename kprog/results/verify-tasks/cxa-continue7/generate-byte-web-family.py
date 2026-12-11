import os,pathlib,runpy,shutil,sys
raw=pathlib.Path('/workspaces/kprog-raw/cxa-spill5');scratch=pathlib.Path('/var/tmp/kprog-tmp/cxa-spill5')
original=shutil.rmtree
def retain_before(path,*args,**kwargs):
    p=pathlib.Path(path)
    if (p/'generated').is_dir():
        cache=scratch/'cache-byte-web'/p.name;cache.mkdir(parents=True,exist_ok=True)
        for item in (p/'generated').iterdir():
            if item.name.endswith('.before.mir')or item.name.endswith('.shaped.mir'):
                shutil.copyfile(item,cache/item.name)
    return original(path,*args,**kwargs)
shutil.rmtree=retain_before
os.environ['ARCH']='arm64';os.environ['KERNEL_BTF']='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux'
sys.argv=['gen.py',str(raw/'family16.tsv'),str(raw/'gen-byte-web'),str(scratch/'family16'),'1']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-cxa-spill5/kprog/verify/gen.py',run_name='__main__')
