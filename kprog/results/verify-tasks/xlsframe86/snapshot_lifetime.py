from pathlib import Path
from collections import deque
import sys,re,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe86/kprog')
from verifier_shaping import machine_blocks
p=Path('/var/tmp/kprog-tmp/xlsframe86/measurement/pre-color-1.mir')
blocks=machine_blocks(p.read_text().split('body:             |',1)[1])
load=re.compile(r'\s*(?:dead )?\$r(\d+) = LDD %stack\.1325, 0(?:, debug-location !\d+)?(?: :: .*)?')
store=re.compile(r'\s*STD (?:killed )?\$r(\d+), %stack\.1325, 0(?:, debug-location !\d+)?(?: :: .*)?')
root_write=re.compile(r'\s*ST\w+ .*%stack\.1315(?:,|$)')
queue=deque([(next(iter(blocks)),0,None)]);seen=set();bad=None;reloads=0
while queue and bad is None:
 n,state,write=queue.popleft()
 if (n,state) in seen:continue
 seen.add((n,state))
 for i,l in enumerate(blocks[n]['lines']):
  if store.fullmatch(l):state=1;write=None
  elif state and root_write.match(l):state=2;write=dict(block=n,instruction=i,opcode=l.strip().split()[0])
  if load.fullmatch(l):
   reloads+=1
   if state==2:bad=dict(reload=dict(block=n,instruction=i),intervening_root_write=write)
   if bad:break
 queue.extend((target,state,write) for target in blocks[n]['successors'])
result=dict(request='post-LSEu4v',input=str(p),slot=1325,root=1315,offset=32138,visited_states=len(seen),reloads_visited=reloads,root_changes_before_reload=bad is not None,witness=bad)
Path('/workspaces/kprog-raw/xlsframe86/snapshot-lifetime.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
