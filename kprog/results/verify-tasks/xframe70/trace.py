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
report={'mir':str(p),'blocks':len(blocks),'accesses':accesses,'reaching_r5':[]}
for n in [188109,188185,188189,188193,188197,188201,188205,188209,188213,188267,190540,190544,190598]:
 b=blocks[n]
 selected={0,len(b['lines'])}
 selected.update(a['index'] for uses in accesses.values() for a in uses if a['block']==n)
 for i in sorted(selected):report['reaching_r5'].append(dict(block=n,index=i,**reaching(n,i,5)))
chosen={188109,188267,190598,*range(188180,188216),*range(190530,190550)}
(root/'blocks.json').write_text(json.dumps({n:dict(**blocks[n],parents=sorted(parents[n]),liveins=sorted(blocks[n]['liveins'])) for n in []}))
out={n:dict(label=blocks[n]['label'],lines=blocks[n]['lines'],parents=sorted(parents[n]),successors=blocks[n]['successors']) for n in chosen}
(root/'blocks.json').write_text(json.dumps(out,indent=2)+'\n')
(root/'reaching.json').write_text(json.dumps(report,indent=2)+'\n')
for a in report['reaching_r5']:
 if a['block'] in [188185,188267,190598]:print(a)
(root/'trace.finished').write_text('complete\n')
