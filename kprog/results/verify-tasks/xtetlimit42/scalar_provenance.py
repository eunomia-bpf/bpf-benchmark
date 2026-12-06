import json,re,sys
from pathlib import Path
from collections import deque
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit42/kprog')
from verifier_shaping import machine_blocks,register_effects
r=Path('/workspaces/kprog-raw/xtetlimit42');s=Path('/var/tmp/kprog-tmp/xtetlimit42/candidate-packed.mir').read_text().rsplit('body:             |',1)[1];blocks=machine_blocks(s);parents={n:set() for n in blocks}
for n,b in blocks.items():
 for t in b['successors']:parents[t].add(n)
x=json.loads((r/'slot216-lifetime.json').read_text());roots=[]
for a in x['accesses']:
 if not a['operation'].startswith('STW32'):continue
 reg=int(re.search(r'\$w(\d+)',a['operation'])[1]);q=deque([(a['block'],a['index'],reg)]);seen=set();found=[]
 while q:
  n,end,reg=q.popleft()
  if (n,end,reg) in seen:continue
  seen.add((n,end,reg))
  for i in range(end-1,-1,-1):
   line=blocks[n]['lines'][i]
   if reg not in register_effects(line)[1]:continue
   copy=re.fullmatch(r'\s*\$[rw]\d+ = (?:COPY|MOV_rr) (?:killed )?\$[rw](\d+)(?:,.*)?',line)
   if copy:q.append((n,i,int(copy[1])))
   else:found.append(dict(block=n,index=i,instruction=line.strip()))
   break
  else:
   q.extend((p,len(blocks[p]['lines']),reg) for p in parents[n])
 roots.append(dict(store=a,definition_roots=found,states=len(seen)))
(r/'scalar-provenance.json').write_text(json.dumps(roots,indent=2));print('\n'.join(str((a['store']['block'],len(a['definition_roots']),[x['instruction'][:100] for x in a['definition_roots'][:3]])) for a in roots))
