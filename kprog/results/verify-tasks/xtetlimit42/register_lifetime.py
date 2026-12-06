import sys,json,re
from pathlib import Path
from collections import Counter
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit42/kprog')
from verifier_shaping import machine_blocks,register_effects
r=Path('/workspaces/kprog-raw/xtetlimit42');s=Path('/var/tmp/kprog-tmp/xtetlimit42/candidate-packed.mir').read_text().rsplit('body:             |',1)[1];blocks=machine_blocks(s)
x=json.loads((r/'slot216-lifetime.json').read_text());live_before=dict.fromkeys(blocks,False)
for a in x['accesses']:
 if 'LDW32' in a['operation']:live_before[a['block']]=True
changed=True
while changed:
 changed=False
 for n,b in reversed(list(blocks.items())):
  live=any(live_before[t] for t in b['successors'])
  for l in reversed(b['lines']):
   if re.search(r'%stack\.216(?!\d)',l):live=not l.lstrip().startswith('STW32 ')
  if live!=live_before[n]:live_before[n]=live;changed=True
conflicts=Counter();saturated=[]
for n,b in blocks.items():
 slotlive=any(live_before[t] for t in b['successors']);registerlive=set().union(*(blocks[t]['liveins'] for t in b['successors']))
 for i,l in reversed(list(enumerate(b['lines']))):
  if l.lstrip().startswith(('DBG_','successors:','liveins:')):continue
  uses,defs=register_effects(l)
  if re.search(r'%stack\.216(?!\d)',l):slotlive=not l.lstrip().startswith('STW32 ')
  if slotlive:
   for reg in (registerlive|uses|defs)&set(range(10)):conflicts[reg]+=1
   if len(registerlive&set(range(10)))==10 and len(saturated)<3:saturated.append(dict(block=n,index=i,instruction=l.strip()))
  registerlive=(registerlive-defs)|uses
result=dict(slot=216,register_conflicts=dict(sorted(conflicts.items())),all_registers_live_examples=saturated,interpretation='Each physical register is used or defined while slot 216 is live; a fixed-register replacement is unavailable. This count does not test register splitting.')
(r/'register-lifetime.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
