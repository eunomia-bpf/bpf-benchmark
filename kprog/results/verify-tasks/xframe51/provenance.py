from pathlib import Path
from collections import Counter,defaultdict
import re,json
OUT=Path('/workspaces/kprog-raw/xframe51')
REF=re.compile(r'%[-\w.$]+')
def run(p):
 post=p.parts[-3][-11:]
 pressure=json.loads((Path('/workspaces/kprog-raw/xframe50')/(post+'-byte-pressure.json')).read_text())
 cells={c['id']:c for c in pressure['cells'] if c['entry_live_bytes']}
 defs={};allocas={};stores=defaultdict(list);loads=defaultdict(list);slotmap=defaultdict(set);blocks={};cur='';body=False;entry=None;current=None
 for number,line in enumerate(p.open(),1):
  if 'body:             |' in line:body=True;continue
  if not body:
   label=re.match(r'^  ([\w.$-]+):',line)
   if label:cur=label[1];blocks.setdefault(cur,dict(line=number,terminator=''))
   t=line.strip();m=re.match(r'(%[-\w.$]+) = (.*)',t)
   if m:
    defs[m[1]]=(m[2],cur,number)
    if m[2].startswith('alloca '):allocas[m[1]]=m[2]
   m=re.match(r'store(?: volatile)? ptr ([^,]+), ptr (%[-\w.$]+),',t)
   if m:stores[m[2]].append(dict(value=m[1],block=cur,line=number,instruction=t))
   m=re.match(r'(%[-\w.$]+) = load(?: volatile)? ptr, ptr (%[-\w.$]+),',t)
   if m:loads[m[2]].append(dict(value=m[1],block=cur,line=number,instruction=t))
   if t.startswith(('br ','switch ','ret ')) and cur in blocks:blocks[cur]['terminator']=t
  else:
   m=re.match(r'  bb\.(\d+)',line)
   if m:current=int(m[1]);entry=current if entry is None else entry
   slots=set(map(int,re.findall(r'%stack\.(\d+)\b',line)))&cells.keys()
   ir=set('%'+v for v in re.findall(r'%ir\.([-\w.$]+)',line))
   for s in slots:slotmap[s]|=ir
 def origins(values):
  todo=list(values);seen=set();roots={};steps=0
  while todo:
   v=todo.pop();steps+=1
   if v in seen:continue
   seen.add(v)
   d=defs.get(v)
   if not d:
    roots[(v,'constant_or_input')]=dict(kind='constant_or_input',value=v);continue
   text,block,line=d
   kind= 'private_alloca' if text.startswith('alloca ') else 'auxiliary_reload' if re.match(r'load(?: volatile)? ptr, ptr (%[-\w.$]+)',text) and re.match(r'load(?: volatile)? ptr, ptr (%[-\w.$]+)',text)[1] in allocas else 'memory_load' if text.startswith(('load ','load volatile ')) else 'call_result' if re.search(r'\bcall\b',text) else 'scalar_representation' if text.startswith('inttoptr ') else None
   if kind:
    roots[(v,kind)]=dict(kind=kind,value=v,instruction=text,block=block,line=line);continue
   deps=[x for x in REF.findall(text) if x in defs]
   if deps:todo.extend(deps)
   else:roots[(v,'computed')]=dict(kind='computed',value=v,instruction=text,block=block,line=line)
  return list(roots.values()),bool(todo)
 result=[]
 for s,c in cells.items():
  mappings=sorted(slotmap[s]);a=[x for x in mappings if x in allocas]
  assert len(a)==1,(s,mappings)
  ptr=a[0];ss=stores[ptr];roots={};cut=False
  rr,cut=origins(st['value'] for st in ss)
  for r in rr:roots[(r['kind'],r['value'])]=r
  rr=list(roots.values());first=loads[ptr][0] if loads[ptr] else None
  result.append(dict(slot=s,ir_alloca=ptr,declaration=allocas[ptr],entry_live_bytes=c['entry_live_bytes'],peak_live_bytes=c['peak_live_bytes'],entry_read_witness=c.get('entry_read_witness'),pointer_stores=len(ss),pointer_loads=len(loads[ptr]),entry_block_stores=[st for st in ss if st['block'] in ('1','entry')],first_read=first,store_examples=ss[:3],root_counts=dict(Counter(r['kind'] for r in rr)),root_examples=[next(r for r in rr if r['kind']==k) for k in sorted({r['kind'] for r in rr})],source_walk_truncated=cut))
 summary=dict(request=post,mir=str(p),generator_commit='8a720d46a6a48ee411303e8034f49fdae18b2baf',peak=pressure['peak'],entry_bytes=pressure['entry_live_bytes'],entry_cells=len(result),entry_cells_at_peak=sum(bool(c['peak_live_bytes']) for c in result),entry_bytes_at_peak=sum(len(set(c['entry_live_bytes'])&set(c['peak_live_bytes'])) for c in result),pointer_allocas=sum(c['declaration'].startswith('alloca ptr,') for c in result),root_counts=dict(sum((Counter(c['root_counts']) for c in result),Counter())),cells=result)
 dest=OUT/(post+'-provenance.json');dest.write_text(json.dumps(summary,indent=2))
 print(post,'entry-cells',summary['entry_cells'],'pointer-allocas',summary['pointer_allocas'],'at-peak',summary['entry_bytes_at_peak'],'roots',summary['root_counts'],flush=True)
for p in Path('/var/tmp/kprog-tmp/xframe50').glob('*/generated/trusted_x86.bpf.before.mir'):run(p)
