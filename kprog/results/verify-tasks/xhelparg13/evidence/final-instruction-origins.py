import re,gzip,subprocess
from pathlib import Path
from collections import deque
r=Path('/workspaces/kprog-raw/xhelparg12');out=[]
for post,index in [('post-LfbSoQ',153453),('post-3EJcuD',155517),('post-dn41Tr',184958)]:
 obj=next((r/'round6/gen').glob('*-'+post+'/trusted_x86.bpf.o'))
 p=subprocess.run(['python3','/workspaces/kprog-raw/xrange8/xrange9/anchored/btf-near.py',str(obj),str(index)],capture_output=True,text=True,check=True)
 out.append(f'{post} final round6 B{index}');out.append(p.stdout)
 lines=(r/(post+'.current.c')).read_text().splitlines();rendered=[];bound=None
 for l in lines:
  if 'X86_SIM_L_COPY_SCALAR8_INTO' in l:
   bound=l.split('__x86_copy_result, ',1)[1].rsplit(', ',2)[0]
  rendered.append(l)
  if '__u64 __x86_byte = __x86_copy_result & 255ULL;' in l:
   rendered.extend([f'\t\t\t__u64 __x86_bound = ({bound}) & 4095ULL;',
    '\t\t\t/* Native count is within its bound; a nonzero last byte reaches the bound. */',
    '\t\t\t__x86_count %= __x86_bound + 1ULL;',
    '\t\t\tif (__x86_byte) __x86_count = __x86_bound;'])
 candidates=[]
 for row in p.stdout.splitlines():
  cols=row.split('\t')
  if len(cols)>3 and cols[0].isdigit() and int(cols[0])<=index and 'trusted_x86.bpf.c' in cols[1]:
   candidates.append((int(cols[0]),int(cols[2])))
 if candidates:
  _,line=max(candidates);labels=re.findall(r'x86_l_([0-9a-f]+):','\n'.join(rendered[:line]))
  if labels:
   pc=labels[-1];out.append(f'{post}: nearest generated C location line {line}, P+0x{pc}')
   plines=(r/(post+'.P.txt')).read_text().splitlines()
   n=next((n for n,l in enumerate(plines) if l.startswith(pc+':')),None)
   if n is not None:out.extend(plines[max(0,n-5):n+6])
 log=next((r/'round6/verdicts').glob('*-'+post+'.log.gz'))
 out.append('Closing register and branch state:')
 out.extend(l.rstrip()[:1400] for l in deque(gzip.open(log,'rt'),maxlen=27))
 out.append('')
d=Path('/workspaces/repository/kprog/results/verify-tasks/xhelparg13/evidence')
(d/'final-instruction-origins.txt').write_text('\n'.join(out)+'\n')
(d/'final-instruction-origins.py').write_text(Path(__file__).read_text())
print('\n'.join(l for l in out if 'nearest generated' in l))
