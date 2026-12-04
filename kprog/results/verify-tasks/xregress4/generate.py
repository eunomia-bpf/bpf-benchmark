import sys,runpy,shutil,re,json,subprocess
from pathlib import Path
d=Path(sys.argv[1]); scratch=Path('/var/tmp/kprog-tmp/xregress4')/d.name
real=shutil.rmtree
def keep(p,*a,**kw):
 p=Path(p)
 if p.parent==scratch and (p/'generated/trusted_x86.bpf.packed.mir').exists():
  dest=d/'mir'/p.name;dest.mkdir(parents=True,exist_ok=True)
  for n in ('trusted_x86.bpf.packed.mir','trusted_x86.bpf.packed.lowering.json'):
   if (p/'generated'/n).exists():shutil.copyfile(p/'generated'/n,dest/n)
 return real(p,*a,**kw)
shutil.rmtree=keep
sys.argv=['gen.py',str(d.parent/'requests.tsv'),str(d/'gen'),str(scratch),'3']
try: runpy.run_path('/var/tmp/kprog-worktrees/kprog-xregress4/kprog/verify/gen.py',run_name='__main__')
finally:
 for p in (d/'gen').glob('*/trusted_x86.bpf.o'):
  text=subprocess.check_output(['llvm-objdump-18','-d',str(p)],text=True)
  offsets=[int(x) for x in re.findall(r'r10 - (0x[0-9a-f]+|\d+)',text) for x in [str(int(x,0))]]
  print(p.parent.name,'frame',max(offsets,default=0),flush=True)
