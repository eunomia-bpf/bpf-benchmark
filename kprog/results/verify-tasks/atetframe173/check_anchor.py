from pathlib import Path
from collections import deque
import re,json
s=Path('/var/tmp/kprog-tmp/atetframe172/generate/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/generated/trusted_arm64.bpf.before.mir').read_text().split('body:             |',1)[1]
bs={};n=None
for l in s.splitlines():
 m=re.match(r'  bb\.(\d+)',l)
 if m:n=int(m[1]);bs[n]=dict(lines=[],next=[])
 elif n is not None:
  bs[n]['lines'].append(l)
  if l.strip().startswith('successors:'):bs[n]['next']=list(map(int,re.findall(r'%bb\.(\d+)',l)))
loads={(n,i):set() for n,b in bs.items() for i,l in enumerate(b['lines']) if 'LDD %stack.530,' in l}
q=deque([(next(iter(bs)),0)]);seen=set();writes=set();anchor=[]
while q:
 n,state=q.popleft()
 if (n,state) in seen:continue
 seen.add((n,state))
 for i,l in enumerate(bs[n]['lines']):
  if l.strip().startswith('STD') and '%stack.522,' in l:
   if n==10874:state=1;anchor.append((n,i,l.strip()))
   elif state:state=2;writes.add((n,l.strip()))
  if (n,i) in loads:loads[n,i].add(state)
 q.extend((t,state) for t in bs[n]['next'])
p=dict(candidate_slot=530,anchor_slot=522,anchor=anchor,loads=[dict(block=n,index=i,states=sorted(v)) for (n,i),v in loads.items()],writes=sorted(writes),safe=all(v=={1} for v in loads.values()))
Path('/workspaces/kprog-raw/atetframe173/anchor-evidence.json').write_text(json.dumps(p,indent=2)+'\n');print(json.dumps(p))
