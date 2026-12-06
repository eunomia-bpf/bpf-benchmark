from pathlib import Path
from collections import deque
import re,json,sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe59/kprog')
import verifier_shaping as v
r=Path('/workspaces/kprog-raw/xlsframe59');s=Path('/var/tmp/kprog-tmp/xlsframe59')
t=(s/'LSEu4v.separate-ext.mir').read_text();body=next(d.split('body:             |',1)[1] for d in t.split('\n---\n') if 'body:             |' in d);blocks=v.machine_blocks(body)
j=json.loads((r/'register4-shadow.json').read_text());tag=j['byte_storage'];parents={n:[] for n in blocks}
for n,b in blocks.items():
 for succ in b['successors']:parents[succ].append(n)
def ins(n):return [l.strip().split(', debug-location')[0] for l in blocks[n]['lines'] if l.strip() and not l.strip().startswith(('liveins:','successors:','DBG_'))]
a=ins(30109);pos=a.index('$w4 = LDB32 %stack.'+str(tag)+', 0');assert a[pos+1]=='$w4 = AND_ri_32 killed $w4, 255'
q=deque(parents[30109]);seen=set();defs=[];writes=[];unbound=[]
while q:
 n=q.popleft()
 if n in seen:continue
 seen.add(n);found=False
 for line in reversed(ins(n)):
  if re.match(r'(?:STW32|STD) .*%stack\.1776, 0',line):writes.append(n)
  _,defined=v.register_effects(line)
  if 4 in defined:defs.append(dict(block=n,instruction=line));found=True;break
 if not found:
  q.extend(parents[n])
  if not parents[n]:unbound.append(n)
assert len(defs)==1 and defs[0]['block']==30094 and defs[0]['instruction']=='$w4 = LDW32 %stack.1776, 0',defs
assert not writes and not unbound
lines=t.splitlines();stores=[i for i,l in enumerate(lines) if re.match(r'\s*STW32 (?:killed )?\$w\d+, %stack\.1776, 0',l)]
assert stores and all(re.match(r'\s*STB32 \$w\d+, %stack\.'+str(tag)+', 0',lines[i+1]) for i in stores)
report=dict(register=4,full_storage=1776,byte_storage=tag,use_block=30109,mask_preserved=True,reaching_definitions=defs,backward_blocks=len(seen),intervening_component_writes=writes,entry_without_definition=unbound,matching_byte_stores=len(stores),payload_storage=1295)
(r/'register4-proof.json').write_text(json.dumps(report,indent=2)+'\n');print('register4 proof: one reaching full-word definition; matched byte stores',len(stores),'; mask preserved')
