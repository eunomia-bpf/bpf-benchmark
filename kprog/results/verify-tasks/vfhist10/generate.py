import importlib.util,shutil,json
from pathlib import Path
s=importlib.util.spec_from_file_location('generation','/var/tmp/kprog-worktrees/kprog-vfhist10/kprog/verify/gen.py')
g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
original=shutil.rmtree
def retain(path,*a,**kw):
 if Path(path).name.endswith('post-x5cCW4') and Path(path).exists():return
 return original(path,*a,**kw)
shutil.rmtree=retain
raw=Path('/workspaces/kprog-raw/vfhist10')
row=Path('/workspaces/repository/kprog/results/verify-tasks/vfhist6/requests.tsv').read_text().rstrip('\n').split('\t')
(raw/'requests.tsv').write_text('\t'.join(row)+'\n')
print(g.one(row,str(raw/'gen'),'/var/tmp/kprog-tmp/vfhist10/generated'),flush=True)
