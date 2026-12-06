import sys,re,json
from pathlib import Path
from collections import deque
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit42/kprog')
from verifier_shaping import machine_blocks
r=Path('/workspaces/kprog-raw/xtetlimit42');p=Path('/var/tmp/kprog-tmp/xtetlimit42/candidate-packed.mir')
doc=next(s for s in p.read_text().split('\n---\n') if '%stack.216,' in s);head,body=doc.split('body:             |',1);blocks=machine_blocks(body)
parents={n:set() for n in blocks};uses={};kills={};refs=[]
for n,b in blocks.items():
 read=written=False
 for t in b['successors']:parents[t].add(n)
 for i,line in enumerate(b['lines']):
  if not re.search(r'%stack\.216(?!\d)',line):continue
  store=line.lstrip().startswith('STW32 ');read|=not store and not written;written|=store;refs.append(dict(block=n,index=i,operation=line.strip()))
 uses[n]=read;kills[n]=written
before=dict.fromkeys(blocks,False);after=dict(before);q=deque(blocks);queued=set(q)
while q:
 n=q.popleft();queued.remove(n);out=any(before[t] for t in blocks[n]['successors']);inc=uses[n] or out and not kills[n];after[n]=out
 if inc!=before[n]:
  before[n]=inc
  for t in parents[n]-queued:q.append(t);queued.add(t)
for n,b in blocks.items():
 live=after[n]
 for i,line in reversed(list(enumerate(b['lines']))):
  if re.search(r'%stack\.216(?!\d)',line):
   ref=next(x for x in refs if x['block']==n and x['index']==i);ref['live_after']=live;live=not line.lstrip().startswith('STW32 ')
# retain local scalar provenance at each definition and at the single load
context={str(x['block']):blocks[x['block']] for x in refs}
result=dict(source='9001dc2739',slot=216,accesses=refs,live_in_blocks=sum(before.values()),live_out_blocks=sum(after.values()),context=context)
(r/'slot216-lifetime.json').write_text(json.dumps(result,indent=2,default=list));print(json.dumps({k:v for k,v in result.items() if k!='context'},indent=1))
