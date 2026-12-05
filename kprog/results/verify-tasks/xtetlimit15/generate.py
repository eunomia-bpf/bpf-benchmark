import shutil,runpy,sys
from pathlib import Path
original=shutil.rmtree
out=Path('/workspaces/kprog-raw/xtetlimit15')
def remove(path,*args,**kw):
 p=Path(path)
 if p.is_dir():
  for source in p.glob('generated/trusted_x86.bpf.c'):
   shutil.copyfile(source,out/'trusted_x86.bpf.c')
 return original(path,*args,**kw)
shutil.rmtree=remove
sys.argv=['kprog/verify/gen.py',str(out/'requests.tsv'),str(out/'gen'),'/var/tmp/kprog-tmp/xtetlimit15', '1']
runpy.run_path('kprog/verify/gen.py',run_name='__main__')
