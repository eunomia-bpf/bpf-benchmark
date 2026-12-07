import importlib.util,sys,shutil
from pathlib import Path
s=importlib.util.spec_from_file_location('generation','/var/tmp/kprog-worktrees/kprog-vfhist6/kprog/verify/gen.py')
g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
original=shutil.rmtree
def retain(path,*a,**kw):
    if Path(path).name.endswith('post-x5cCW4') and Path(path).exists(): return
    return original(path,*a,**kw)
shutil.rmtree=retain
row=Path('/workspaces/kprog-raw/vfhist6/requests.tsv').read_text().rstrip('\n').split('\t')
print(g.one(row, '/workspaces/kprog-raw/vfhist6/gen-baseline', '/var/tmp/kprog-tmp/vfhist6/baseline'),flush=True)
