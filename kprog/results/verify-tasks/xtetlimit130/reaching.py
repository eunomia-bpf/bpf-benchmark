from pathlib import Path
import sys,importlib.util,json,re
from collections import deque
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit130');R=Path('/workspaces/kprog-raw/xtetlimit130');sys.path.insert(0,str(W/'kprog'))
s=importlib.util.spec_from_file_location('shape',W/'kprog/verifier_shaping.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
g=Path((R/'base-intermediates.txt').read_text().strip());head,body=(g/'trusted_x86.bpf.before.mir').read_text().split('body:             |',1);blocks=m.machine_blocks(body)
d=json.loads((R/'base-before-peak.json').read_text());parents={n:set() for n in blocks}
for n,b in blocks.items():
 for t in b['successors']:parents[t].add(n)
values=[]
for v in d['live_values']:
 slot=v['slot'];q=deque([(d['block'],d['index'])]);seen=set();defs={};addresses={};unknown=False
 pat=re.compile(r'%stack\.'+str(slot)+r'(?!\d)')
 while q:
  n,end=q.popleft()
  if (n,end) in seen:continue
  seen.add((n,end));full=False
  for i in range(end-1,-1,-1):
   l=blocks[n]['lines'][i]
   if not pat.search(l):continue
   rec=dict(block=n,index=i,instruction=l.strip())
   if l.strip().startswith('ST'):
    defs[n,i]=rec
    width=8 if re.search(r'\bSTD(?:_imm)?\b',l) else 4 if re.search(r'\bSTW(?:32|_imm)\b',l) else 0
    if width>=v['size']:full=True;break
   elif 'MOV_rr %stack.' in l or 'FI_ri %stack.' in l:addresses[n,i]=rec
  if not full:
   if not parents[n]:unknown=True
   q.extend((p,len(blocks[p]['lines'])) for p in parents[n])
 values.append(dict(slot=slot,size=v['size'],reaching_stores=list(defs.values()),address_sites=list(addresses.values()),path_without_direct_full_store=unknown))
(R/'peak-reaching-values.json').write_text(json.dumps(dict(block=d['block'],index=d['index'],values=values),indent=2)+'\n')
print('peak values',len(values),'reaching store sites',sum(len(v['reaching_stores']) for v in values),'address sites',sum(len(v['address_sites']) for v in values))
