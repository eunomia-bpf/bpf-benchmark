from pathlib import Path
import gzip,shutil,sys,runpy,json,datetime
r=Path('/workspaces/kprog-raw/xframe108');base=Path('/var/tmp/kprog-tmp/xframe108/generate');original=shutil.rmtree
def capture(path,*args,**kwargs):
 p=Path(path)
 if p.is_relative_to(base) and p.exists():
  key=p.relative_to(base).parts[0];d=r/'mir2'/key;d.mkdir(parents=True,exist_ok=True)
  for pattern in ['*.before.mir','*.packed.mir','*.frame-choice.json','generation.log','result.json','commands.jsonl']:
   for f in p.glob('**/'+pattern):
    try:
     with f.open('rb') as src,gzip.open(d/(f.name+'.gz'),'wb',compresslevel=3) as dst:shutil.copyfileobj(src,dst)
    except FileNotFoundError:pass
 return original(path,*args,**kwargs)
shutil.rmtree=capture
sys.argv=['gen.py',str(r/'pilot.tsv'),str(r/'gen'),str(base),'1']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-xframe108/kprog/verify/gen.py',run_name='__main__')
