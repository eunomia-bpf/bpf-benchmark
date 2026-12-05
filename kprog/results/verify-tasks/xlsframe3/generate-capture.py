from pathlib import Path
import shutil,gzip,sys,runpy,json
r=Path('/workspaces/kprog-raw/xlsframe3');base=Path('/var/tmp/kprog-tmp/xlsframe3/generate')
original=shutil.rmtree
saved=[]
def capture(path,*args,**kwargs):
 p=Path(path)
 if p.is_relative_to(base) and p.exists():
  for suffix in ['before.mir','packed.mir','frame-choice.json']:
   for f in p.glob('**/trusted_x86.bpf.'+suffix):
    target=r/('post-LSEu4v.'+suffix+'.gz')
    with f.open('rb') as src,gzip.open(target,'wb') as dst:shutil.copyfileobj(src,dst)
    saved.append(dict(source=str(f),target=str(target),bytes=f.stat().st_size))
  (r/'captured.json').write_text(json.dumps(saved,indent=2))
  if saved and len({x['target'] for x in saved}) != 3:
   raise RuntimeError('Incomplete compiler intermediate capture')
 return original(path,*args,**kwargs)
shutil.rmtree=capture
sys.argv=['gen.py','/workspaces/kprog-raw/xlsframe1/requests.tsv',str(r/'gen'),str(base),'1']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-xlsframe1/kprog/verify/gen.py',run_name='__main__')
