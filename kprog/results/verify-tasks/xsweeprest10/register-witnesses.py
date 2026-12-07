import json,sys,re,collections
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xsweeprest10/kprog')
import verifier_shaping as v
s=Path('/var/tmp/kprog-tmp/xsweeprest7/retained-intermediates/trusted_x86.bpf.packed.mir').read_text();d=next(x for x in s.split('\n---\n') if 'body:             |' in x);blocks=v.machine_blocks(d.split('body:             |')[1]);report=[]
for reg in range(6,10):
 queue=collections.deque([(15,77,[])]);seen=set();result=None
 while queue:
  n,start,path=queue.popleft()
  if (n,start) in seen:continue
  seen.add((n,start));path=path+[n]
  for i in range(start,len(blocks[n]['lines'])):
   line=blocks[n]['lines'][i]
   if line.lstrip().startswith(('DBG_','liveins:','successors:')):continue
   reads,writes=v.register_effects(line)
   if reg in reads:result=dict(register=reg,kind='read-before-definition',block=n,index=i,instruction=line.strip(),path=path);break
   if reg in writes:break
  else:
   queue.extend((t,0,path) for t in blocks[n]['successors']);continue
  if result:break
 report.append(result or dict(register=reg,kind='no-old-value-use'))
Path('/workspaces/kprog-raw/xsweeprest10/register-witnesses.json').write_text(json.dumps(report,indent=2))
for r in report:print(r)
