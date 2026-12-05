import gzip,json,re,sys,time
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe70/kprog')
import verifier_shaping as v
root=Path('/workspaces/kprog-raw/xframe70')
p=next(Path('/workspaces/kprog-raw/xframe67/mir').glob('*/*.before.mir.gz'))
with gzip.open(p,'rt') as f:text=f.read()
document=next(d for d in text.split('\n---\n') if 'body:             |' in d)
blocks=v.machine_blocks(document.split('body:             |',1)[1])
del text,document
parents={n:set() for n in blocks}
for n,b in blocks.items():
 for child in b['successors']:parents[child].add(n)
def reaching(n,end,reg):
 queue=[(n,end)];seen=set();defs=[]
 while queue:
  n,end=queue.pop()
  if (n,end) in seen:continue
  seen.add((n,end))
  for i in range(end-1,-1,-1):
   line=blocks[n]['lines'][i]
   if reg in v.register_effects(line)[1]:
    defs.append(dict(block=n,index=i,instruction=line.strip()));break
  else:
   if not parents[n]:defs.append(dict(block=n,index=-1,instruction='entry live-in'))
   queue.extend((p,len(blocks[p]['lines'])) for p in parents[n])
 return dict(definitions=sorted(defs,key=lambda x:(x['block'],x['index'])),visited=len(seen))
accesses={s:[] for s in range(338,346)}
for n,b in blocks.items():
 for i,line in enumerate(b['lines']):
  for slot in map(int,re.findall(r'%stack\.(\d+)',line)):
   if slot in accesses:accesses[slot].append(dict(block=n,index=i,instruction=line.strip()))
report={'predicate_definitions': reaching(188265, next(a['index'] for a in accesses[345] if a['block']==188265),3)}
chosen={188265,188213,188214,188215}
chosen.update(x['block'] for x in report['predicate_definitions']['definitions'])
report['blocks']={n:dict(lines=blocks[n]['lines'],parents=sorted(parents[n]),successors=blocks[n]['successors']) for n in chosen}
(root/'cell345.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['predicate_definitions'])
