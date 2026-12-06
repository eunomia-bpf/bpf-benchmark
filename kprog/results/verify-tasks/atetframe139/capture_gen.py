import sys,shutil,runpy,json
from pathlib import Path
original=shutil.rmtree
def remove(path,*a,**kw):
 p=Path(path)
 if p.is_dir() and p.name.endswith(('post-BZEDvA', 'post-TNNfTY')):
  files=list(p.rglob('*.mir'))
  dest=Path('/var/tmp/kprog-tmp/atetframe139/captured-candidate')/p.name;dest.mkdir(parents=True,exist_ok=True)
  summary=[]
  for n,f in enumerate(files):
   target=dest/(str(n)+'-'+f.name);shutil.copyfile(f,target);summary.append(dict(source=str(f),captured=str(target),bytes=target.stat().st_size))
  if files:Path('/workspaces/kprog-raw/atetframe139/diagnostic-captured-mir.json').write_text(json.dumps(summary,indent=2)+'\n')
 return original(path,*a,**kw)
shutil.rmtree=remove
sys.argv=['gen.py','/workspaces/kprog-raw/atetframe139/requests.tsv','/workspaces/kprog-raw/atetframe139/gen','/var/tmp/kprog-tmp/atetframe139/diagnostic','2']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-atetframe139/kprog/verify/gen.py',run_name='__main__')
