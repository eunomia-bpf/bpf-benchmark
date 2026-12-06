"""Compute reaching definitions for the measured deepest cell."""
from pathlib import Path
from collections import deque
import json,re
R=Path('/workspaces/kprog-raw/xtetlimit126');J=json.loads((R/'backend-frame-evidence.json').read_text());G=Path(J['intermediates'])
t=(G/'trusted_x86.bpf.before.mir').read_text();h,body=t.split('body:             |',1);blocks={};n=None
for l in body.splitlines():
 m=re.match(r'  bb\.(\d+)',l)
 if m:n=int(m[1]);blocks[n]=dict(label=l.strip(),lines=[],successors=[])
 elif n is not None:
  blocks[n]['lines'].append(l.strip())
  if l.strip().startswith('successors:'):blocks[n]['successors']=list(map(int,re.findall(r'%bb\.(\d+)',l)))
slot=216;stores={};loads={}
for b,d in blocks.items():
 for i,l in enumerate(d['lines']):
  if re.search(r'%stack\.'+str(slot)+r'(?!\d)',l):
   (stores if l.startswith('ST') else loads)[b,i]=l
storeids={p:i for i,p in enumerate(stores)};incoming={b:0 for b in blocks};entry=next(iter(blocks));queue=deque([entry]);seen={entry};observed={p:0 for p in loads}
while queue:
 b=queue.popleft();state=incoming[b]
 for i,l in enumerate(blocks[b]['lines']):
  p=(b,i)
  if p in storeids:state=1<<storeids[p]
  if p in loads:observed[p]|=state
 for target in blocks[b]['successors']:
  old=incoming[target];incoming[target]|=state
  if target not in seen or old!=incoming[target]:seen.add(target);queue.append(target)
records=[]
for (b,i),state in observed.items():
 reaches=[dict(block=p[0],index=p[1],instruction=stores[p],label=blocks[p[0]]['label']) for p,idx in storeids.items() if state & (1<<idx)]
 records.append(dict(load=dict(block=b,index=i,instruction=loads[b,i],label=blocks[b]['label']),reaching_stores=reaches))
ir_values=['29995','29996','29997','30002','30003','30004','44799','44800','44801','44802','44832','45111','45113','45114','45117']
ir=[l.strip() for l in h.splitlines() if re.match(r'\s*%(?:'+ '|'.join(ir_values)+r') = ',l)]
result=dict(request='post-13aOPX',source_commit=J['source_commit'],frame_bytes=J['frame_bytes'],colored_slot=216,frame_slot=64,greedy_slot=247,definitions=len(stores),loads=records,ir_value_expressions=ir,identity_note='MIR frame indices are canonicalized on input; frame slot 64 maps by object order to packed slot 216. Greedy slot 247 is matched by store ordinal within each block.')
(R/'value-lifetime-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
for x in records:print(json.dumps(dict(load_block=x['load']['block'],IR=x['load']['label'],reaching_store_blocks=[y['block'] for y in x['reaching_stores']])))
