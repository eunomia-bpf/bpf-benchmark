import sys,re,json
from pathlib import Path
from collections import deque
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit34/kprog')
from verifier_shaping import machine_blocks
p=Path('/var/tmp/kprog-tmp/xtetlimit34/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/generated/trusted_x86.bpf.packed.mir')
body=p.read_text().split('body:             |',1)[1]; blocks=machine_blocks(body)
# Track every possible most recent definition of either proposed shared cell.
# A reload requires its own cell to be the last writer on every incoming path.
incoming={n:set() for n in blocks};entry=next(iter(blocks));incoming[entry]={None}
queue=deque([entry]);queued={entry};accesses={201:0,215:0}; conflicts=set(); transfers=0
for b in blocks.values():
 for l in b['lines']:
  for s in accesses:
   if re.search(r'%stack\.'+str(s)+r'\b',l): accesses[s]+=1
while queue:
 n=queue.popleft();queued.remove(n); state=set(incoming[n]);transfers+=1
 for i,l in enumerate(blocks[n]['lines']):
  ref=re.search(r'%stack\.(201|215)\b',l)
  if not ref:continue
  slot=int(ref[1])
  if l.lstrip().startswith(('STD ','STD_imm ','STW32 ','STW_imm ')):
   state={slot}
  elif ' = LDD ' in l or ' = LDW32 ' in l:
   if state!={slot}:conflicts.add((n,i,slot,tuple(sorted(str(s) for s in state))))
  else:raise AssertionError('non-direct reference')
 for s in blocks[n]['successors']:
  if state-incoming[s]:
   incoming[s]|=state
   if s not in queued:queue.append(s);queued.add(s)
r=dict(slots=[201,215],access_counts=accesses,blocks=len(blocks),transfer_steps=transfers,conflicts=sorted(conflicts),result='pass' if not conflicts else 'fail')
Path('/workspaces/kprog-raw/xtetlimit34/reuse/lifetime-check.json').write_text(json.dumps(r,indent=2)+'\n')
assert not conflicts,r
print('forward last-writer check passed;',len(blocks),'blocks;',sum(accesses.values()),'cell accesses')
