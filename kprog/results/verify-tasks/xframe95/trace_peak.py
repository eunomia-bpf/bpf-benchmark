from pathlib import Path
import json,sys,re
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe95/kprog');import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/xframe95'); docs=Path('/var/tmp/kprog-tmp/xframe94/candidate.packed.mir').read_text().split('\n---\n');b=v.machine_blocks(next(d for d in docs if 'body:             |' in d).split('body:             |',1)[1]); parents={n:set() for n in b}
for n,x in b.items():
 for t in x['successors']:parents[t].add(n)
notes=json.loads(Path('/workspaces/kprog-raw/xframe94/normalizations.json').read_text());mapping={x['slot']:x['storage'] for n in notes for x in n.get('reused_frame_cells',[]) if 'storage' in x}
peak=json.loads(Path('/workspaces/kprog-raw/xframe94/peak.json').read_text())[0]
records=[]
for old in peak['slots']:
 slot=mapping.get(old,old);pat=re.compile(r'%stack\.'+str(slot)+r'(?!\d)');writes={n:[i for i,l in enumerate(x['lines']) if l.lstrip().startswith('ST') and pat.search(l)] for n,x in b.items()};q=[(peak['block'],peak['index']+1)];seen=set();defs=set()
 while q:
  n,end=q.pop()
  if (n,end) in seen:continue
  seen.add((n,end));indices=[i for i in writes[n] if i<end]
  if indices:defs.add((n,indices[-1]))
  else:q.extend((p,len(b[p]['lines'])) for p in parents[n])
 records.append(dict(slot=old,storage=slot,definitions=[dict(block=n,index=i,instructions=b[n]['lines'][max(0,i-3):i+1]) for n,i in sorted(defs)]))
(raw/'peak-definitions.json').write_text(json.dumps(records,indent=2)+'\n')
print('peak definitions:',len(records),'cells; saved',raw/'peak-definitions.json')

(raw/'peak-blocks.json').write_text(json.dumps({str(n):b[n] for n in {peak['block']}|parents[peak['block']]},indent=2,default=list)+'\n')
