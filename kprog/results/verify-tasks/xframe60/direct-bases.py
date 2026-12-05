from pathlib import Path
from collections import defaultdict
import re,json,time
R=Path('/workspaces/kprog-raw/xframe60')
for post in ['post-MtIuQx','post-6yvtCV']:
 defs={};stores=defaultdict(list);known={'%0':('context:%0',0)};start=time.monotonic()
 for l in (Path('/var/tmp/kprog-tmp/xframe57')/post/'trusted_x86.bpf.packed.mir').open():
  if l.startswith('body:'):break
  t=l.strip();m=re.match(r'(%[-\w.$]+) = (.*)',t)
  if m:defs[m[1]]=m[2].split(', !dbg')[0]
  m=re.match(r'store(?: volatile)? ptr (.*), ptr (%[-\w.$]+), align',t)
  if m:stores[m[2]].append(m[1])
 cells={v for v,e in defs.items() if e.startswith('alloca ptr')};pending=dict(defs)
 for v,e in defs.items():
  if e.startswith(('tail call ptr ','call ptr ')) and 'asm ' not in e:known[v]=('pointer-call:'+v,0)
 change=True
 while change:
  change=False
  for v,e in list(pending.items()):
   value=None
   if v in known:del pending[v];continue
   if e.startswith(('ptrtoint ptr ','inttoptr i64 ','freeze ptr ','freeze i64 ','bitcast ptr ')):
    m=re.search(r'(?:ptr|i64) (%[-\w.$]+)',e)
    if m:value=known.get(m[1])
   elif e.startswith(('add ','sub ')):
    m=re.match(r'(add|sub)(?: (?:nuw|nsw))* i64 (%[-\w.$]+), (-?\d+)',e)
    if m and m[2] in known:
     b,o=known[m[2]];value=(b,None if o is None else o+int(m[3])*(1 if m[1]=='add' else -1))
   elif e.startswith('getelementptr '):
    m=re.match(r'getelementptr(?: inbounds)? i8, ptr (%[-\w.$]+), i64 (-?\d+)',e)
    if m and m[1] in known:
     b,o=known[m[1]];value=(b,None if o is None else o+int(m[2]))
   elif e.startswith('phi '):
    vals=re.findall(r'\[ ([^,]+), %[-\w.$]+ \]',e);recipes=[known.get(x) for x in vals]
    if recipes and all(x is not None for x in recipes) and len({x[0] for x in recipes})==1:
     value=(recipes[0][0],recipes[0][1] if len(set(recipes))==1 else None)
   if value is not None:known[v]=value;del pending[v];change=True
 groups=defaultdict(lambda:dict(cells=set(),stores=0,offsets=set(),dynamic_offset_stores=0))
 records=[]
 for cell in sorted(cells):
  unresolved=0;gs=defaultdict(int)
  for v in stores[cell]:
   recipe=known.get(v)
   if recipe is None:unresolved+=1;continue
   b,o=recipe;g=groups[b];g['cells'].add(cell);g['stores']+=1;gs[b]+=1
   if o is None:g['dynamic_offset_stores']+=1
   else:g['offsets'].add(o)
  records.append(dict(cell=cell,stores=len(stores[cell]),unresolved_store_expressions=unresolved,known_base_stores=dict(gs)))
 output=dict(request=post,scope='Strict SSA expressions at pointer stores; path-dependent and tag-dependent recipes remain unresolved',groups=[dict(base=b,**{k:sorted(v) if isinstance(v,set) else v for k,v in g.items()}) for b,g in sorted(groups.items())],cells=records,analysis_seconds=round(time.monotonic()-start,2))
 (R/(post+'-direct-bases.json')).write_text(json.dumps(output,indent=2)+'\n')
 print(post,'known groups',len(groups),'shared groups',sum(len(g['cells'])>1 for g in groups.values()),'fully known cells',sum(x['stores']>0 and not x['unresolved_store_expressions'] for x in records),'seconds',output['analysis_seconds'])
