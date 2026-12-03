import json,gzip,re,subprocess
from pathlib import Path
from collections import deque
r=Path('/workspaces/kprog-raw/xhelparg12');out=[]
for b in json.loads((r/'baselines.json').read_text()):
 if b['before']=='accepted':continue
 post=b['post'];log=Path(b['old_verdict']).with_suffix('.log.gz')
 v=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(log)],capture_output=True,text=True,check=True)
 out.append(v.stdout.strip())
 tail=list(deque(gzip.open(log,'rt',errors='replace'),maxlen=40))
 indexes=[int(m[1]) for l in tail if (m:=re.match(r'(\d+): ',l))]
 if indexes:
  index=indexes[-1]
  q=subprocess.run(['python3','/workspaces/kprog-raw/xrange8/xrange9/anchored/btf-near.py',b['old'],str(index)],capture_output=True,text=True,check=True)
  out.append(q.stdout)
  text=r/(post+'.current.c')
  if text.exists():
   lines=text.read_text().splitlines()
   nums=[int(m[1]) for l in q.stdout.splitlines() if (m:=re.search(r'trusted_x86.bpf.c\t(\d+)',l))]
   for n in nums[:8]:
    labels=re.findall(r'x86_l_([0-9a-f]+):','\n'.join(lines[:n]))
    if labels:
     pc=labels[-1]
     out.append(f'{post} generated-line {n} preceding P label 0x{pc}')
     plines=(r/(post+'.P.txt')).read_text().splitlines()
     at=next((j for j,l in enumerate(plines) if l.startswith(pc+':')),None)
     if at is not None:out.extend(plines[max(0,at-3):at+4])
 out.append('Closing checker state:')
 out.extend(l.rstrip()[:1100] for l in tail[-30:])
 out.append('The instruction-limit verdict leaves the P-side cause unestablished; continue B-side shaping.\n')
(r/'origins13.txt').write_text('\n'.join(out)+'\n')
print('\n'.join(l for l in out if 'preceding P' in l or l.startswith('/workspaces/')))
