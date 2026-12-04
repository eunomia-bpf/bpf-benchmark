from pathlib import Path
import csv,subprocess
r=Path('/workspaces/kprog-raw/xrangetr2');f=Path('/workspaces/repository/kprog/results/verify-census-x86/20261204T0137Z-fixed-master/verdicts.tsv');rows={d['post']:d for d in csv.DictReader(f.open(),delimiter='\t')}
result=[]
for line in (r/'requests.tsv').read_text().splitlines():
 run,app,post,*_=line.split('\t');new=r/'current'/(run+'-'+post)/'trusted_x86.bpf.o'
 if not new.exists():continue
 old=rows[post]['B'];p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',old,str(new)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 assert p.returncode in (0,1)
 result.append('\t'.join([post,old,str(new),p.stdout.strip()]))
(r/'census-comparisons.tsv').write_text('request\told_B\tnew_B\tcomparison\n'+'\n'.join(result)+'\n');print('census B comparisons:',len(result))
