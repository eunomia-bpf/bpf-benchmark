import runpy,shutil,sys,json
from pathlib import Path
original=shutil.rmtree
def cleanup(path,*a,**k):
 p=Path(path)
 if any(p.name.endswith(r) for r in ['post-jFjsww','post-8wjan3']) and (p/'generated/trusted_x86.bpf.o').exists():return
 return original(path,*a,**k)
shutil.rmtree=cleanup
sys.argv=['gen.py','/workspaces/kprog-raw/xpair10/requests.tsv','/workspaces/kprog-raw/xpair10/candidate-gen','/var/tmp/kprog-tmp/xpair10','1']
runpy.run_path('/var/tmp/kprog-worktrees/kprog-xpair10/kprog/verify/gen.py',run_name='__main__')
