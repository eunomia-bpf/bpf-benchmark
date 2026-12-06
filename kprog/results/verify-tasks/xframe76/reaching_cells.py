import gzip,json,re,sys
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe75/kprog')
import verifier_shaping as v
p=next(Path('/workspaces/kprog-raw/xframe73/mir').glob('*/*.packed.mir.gz'))
s=gzip.open(p,'rt').read();d=next(d for d in s.split('\n---\n') if 'body:             |' in d);blocks=v.machine_blocks(d.split('body:             |',1)[1]);del s,d
parents={n:[] for n in blocks}
for n,b in blocks.items():
 for t in b['successors']:parents[t].append(n)
refs=json.loads(Path('/workspaces/kprog-raw/xframe76/next-cell-instructions.json').read_text());out={}
for slot,rows in refs.items():
 stores={(x['block'],x['index']) for x in rows if x['instruction'].startswith('ST')}
 init=min(stores);out[slot]=[]
 for row in rows:
  if '= LDD' not in row['instruction']:continue
  queue=[(row['block'],row['index'])];seen=set();reaching=set()
  while queue:
   n,end=queue.pop()
   if (n,end) in seen:continue
   seen.add((n,end))
   for i in range(end-1,-1,-1):
    if (n,i) in stores:reaching.add((n,i));break
   else:
    if not parents[n]:reaching.add((n,-1))
    queue.extend((t,len(blocks[t]['lines'])) for t in parents[n])
  out[slot].append(dict(read=row,reaching=sorted(reaching),entry_zero_reaches=init in reaching,zero_only=reaching=={init}))
 print(json.dumps(dict(slot=slot,reads=len(out[slot]),zero_only=sum(x['zero_only'] for x in out[slot]),zero_join=sum(x['entry_zero_reaches'] and not x['zero_only'] for x in out[slot]),stores=len(stores))))
Path('/workspaces/kprog-raw/xframe76/next-cell-reaching.json').write_text(json.dumps(out,indent=2)+'\n')
