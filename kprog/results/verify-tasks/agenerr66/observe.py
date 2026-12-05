import runpy,sys,shutil
from pathlib import Path
work=Path('/var/tmp/kprog-tmp/agenerr66/gen')
original=shutil.rmtree
def retain(path,*args,**kw):
 p=Path(path)
 if p.parent==work and (p/'generated').exists():
  dst=work.parent/'candidate-intermediates'
  shutil.copytree(p/'generated',dst)
 return original(path,*args,**kw)
shutil.rmtree=retain
sys.argv=['kprog/verify/gen.py','/workspaces/kprog-raw/agenerr66/requests.tsv','/workspaces/kprog-raw/agenerr66/candidate','/var/tmp/kprog-tmp/agenerr66/gen','1']
runpy.run_path('kprog/verify/gen.py',run_name='__main__')
