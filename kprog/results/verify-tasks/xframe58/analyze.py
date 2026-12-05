from pathlib import Path
from collections import defaultdict,deque,Counter
import re,json,time
R=Path('/workspaces/kprog-raw/xframe58')
REF=re.compile(r'%[-\w.$]+'); DEF=re.compile(r'(%[-\w.$]+) = (.*)')
def run(req,slot,cell,tag,shift):
 start=time.monotonic();p=Path(f'/var/tmp/kprog-tmp/xframe57/{req}/trusted_x86.bpf.packed.mir')
 defs={};blocks={};order=[];cur=None;stores=[];reads=[];tagwrites=defaultdict(list);pred=defaultdict(list);blocklines=defaultdict(list)
 with p.open() as f:
  for ln,line in enumerate(f,1):
   if line.startswith('body:'):break
   if line.startswith('  define '):cur='entry';blocks[cur]={'succ':[],'events':[]};order.append(cur)
   m=re.match(r'^  ([\w.$-]+):',line)
   if m:cur=m[1];blocks[cur]={'succ':[],'events':[]};order.append(cur)
   t=line.strip();m=DEF.match(t)
   if m:defs[m[1]]={'expression':m[2].split(', !dbg')[0],'block':cur,'line':ln}
   if cur is None:continue
   blocklines[cur].append((ln,t))
   if 'label %' in t:
    blocks[cur]['succ']+=re.findall(r'label %([-\w.$]+)',t)
   m=re.match(r'store(?: volatile)? ptr ([^,]+), ptr %'+str(cell)+r',',t)
   if m:
    st={'site':len(stores),'value':m[1],'block':cur,'line':ln};stores.append(st);blocks[cur]['events'].append(('store',st))
   m=re.match(r'(%[-\w.$]+) = load(?: volatile)? ptr, ptr %'+str(cell)+r',',t)
   if m:
    rd={'value':m[1],'block':cur,'line':ln};reads.append(rd);blocks[cur]['events'].append(('read',rd))
   m=re.match(r'store(?: volatile)? i64 ([^,]+), ptr %'+str(tag)+r',',t)
   if m:tagwrites[cur].append({'value':m[1],'line':ln})
 for b in order:
  for s in blocks[b]['succ']:
   if s in blocks:pred[s].append(b)
 mask=(1<<64)-1;cache={}
 def bits(v,seen=None):
  try:return (int(v)&mask,(~int(v))&mask)
  except ValueError:pass
  if v in cache:return cache[v]
  seen=set() if seen is None else seen
  if v in seen:return 0,0
  seen=seen|{v};e=defs.get(v,{}).get('expression','');m=re.match(r'(and|or|shl|lshr)(?: (?:disjoint|nuw|nsw|exact))* i\d+ ([^,]+), ([-%\w.$]+)',e);out=(0,0)
  if m:
   op,a,b=m.groups();a1,a0=bits(a,seen);b1,b0=bits(b,seen)
   if op=='and':out=a1&b1,a0|b0
   elif op=='or':out=a1|b1,a0&b0
   elif b.lstrip('-').isdigit() and 0<=int(b)<64:
    k=int(b)
    out=((a1<<k)&mask,((a0<<k)|((1<<k)-1))&mask) if op=='shl' else (a1>>k,(a0>>k)|((mask<<(64-k))&mask) if k else a0)
  elif e.startswith('phi '):
   vals=[x.strip() for x in re.findall(r'\[ ([^,]+), %[-\w.$]+ \]',e)];pairs=[bits(x,seen) for x in vals]
   if pairs:
    one,zero=mask,mask
    for a,b in pairs:one&=a;zero&=b
    out=one,zero
  else:
   m=re.match(r'(zext|trunc|freeze)(?: nneg)? i(\d+) (%[-\w.$]+)(?: to i(\d+))?',e)
   if m:
    op,w,a,d=m.groups();a1,a0=bits(a,seen);w=int(w if op=='zext' else d or w);low=(1<<w)-1
    out=(a1&low,(a0&low)|(~low&mask)) if op=='zext' else (a1,a0)
  cache[v]=out;return out
 def closure(v):
  todo=[v];seen=set();root={};nodes={}
  while todo:
   x=todo.pop()
   if x in seen:continue
   seen.add(x);d=defs.get(x)
   if not d:root[x]={'kind':'constant_or_external'};continue
   e=d['expression'];nodes[x]=d
   if e.startswith(('load ','load volatile ','tail call ','call ','alloca ','inttoptr ')):
    root[x]={'kind':e.split()[0],**d};continue
   todo.extend(x for x in REF.findall(e) if x in defs)
  return root,nodes
 def recipe(v,seen=None):
  if v=='null':return ['constant',0]
  m=re.fullmatch(r'inttoptr \(i64 (-?\d+) to ptr\)',v)
  if m:return ['constant',int(m[1])]
  if v.startswith('@'):return ['global',v]
  seen=set() if seen is None else seen
  if v in seen:return None
  e=defs.get(v,{}).get('expression','');seen=seen|{v}
  m=re.match(r'inttoptr i64 (-?\d+) to ptr',e)
  if m:return ['constant',int(m[1])]
  m=re.match(r'(?:freeze ptr|bitcast ptr) ([^ ,]+)',e)
  if m:return recipe(m[1],seen)
  return None
 for st in stores:
  tw=next((x for x in tagwrites[st['block']] if x['line']>st['line']),None)
  if req=='post-6yvtCV':
   # The tag word is SSA in this replay. Match the field update after the pointer capture.
   after=[(ln,t) for ln,t in blocklines[st['block']] if ln>st['line']]
   cleared=set();inserted=set();tw=None
   for ln,t in after:
    m=DEF.match(t)
    if not m:continue
    v,e=m.groups()
    if e.startswith('and i64 ') and ', '+str(~(15<<shift)) in e:cleared.add(v)
    if re.match(r'shl(?: (?:nuw|nsw))* i64 [^,]+, '+str(shift)+r'(?:,|$)',e):inserted.add(v)
    if e.startswith(('or i64 ','or disjoint i64 ')) and set(REF.findall(e))&cleared and (set(REF.findall(e))&inserted or re.search(r', -?\d+(?:,|$)',e)):tw={'value':v,'line':ln};break
  if tw is None:
   for ln,t in blocklines[st['block']]:
    if ln<=st['line']:continue
    m=DEF.match(t)
    if m and m[2].startswith(('or i64 ','or disjoint i64 ')):
     one,zero=bits(m[1])
     if ((one|zero)>>shift)&15==15:tw={'value':m[1],'line':ln};break
  if tw is None and st['value']=='null':
   for ln,t in blocklines[st['block']]:
    if ln>=st['line']:break
    m=DEF.match(t)
    if m and m[2].startswith('and i64 ') and ', '+str(~(15<<shift)) in m[2]:tw={'value':m[1],'line':ln}
  st['tag_update']=tw;st['tag_shift']=shift
  if tw:
   one,zero=bits(tw['value']);st['known_tag_bits']={'one':(one>>shift)&15,'zero':(zero>>shift)&15}
   st['tag_values']=[i for i in range(16) if i&((one>>shift)&15)==(one>>shift)&15 and i&((zero>>shift)&15)==0]
   roots,nodes=closure(tw['value']);st['tag_definitions']=nodes;st['tag_roots']=roots
  else:st['tag_values']=list(range(16))
  st['base_roots'],st['base_definitions']=closure(st['value']);st['fixed_recipe']=recipe(st['value'])
  st['offset']=0 if st['fixed_recipe'] else None
 incoming={b:0 for b in order};out={b:0 for b in order};queue=deque(order);queued=set(order);initial=1<<len(stores);incoming[order[0]]=initial
 while queue:
  b=queue.popleft();queued.discard(b);v=initial if b==order[0] else 0
  for p in pred[b]:v|=out[p]
  incoming[b]=v
  for k,e in blocks[b]['events']:
   if k=='store':v=1<<e['site']
  if out[b]!=v:
   out[b]=v
   for s in blocks[b]['succ']:
    if s in blocks and s not in queued:queue.append(s);queued.add(s)
 for b in order:
  v=incoming[b]
  for k,e in blocks[b]['events']:
   if k=='store':v=1<<e['site']
   else:
    e['reaching_sites']=[i for i in range(len(stores)) if v>>i&1];e['entry_value_reaches']=bool(v&initial)
    e['fixed_recipes']=[stores[i]['fixed_recipe'] for i in e['reaching_sites']]
 tags=defaultdict(list)
 for st in stores:
  for t in st['tag_values']:tags[t].append(st['site'])
 d=dict(request=req,slot=slot,ir_cell=f'%{cell}',tag_word=f'%{tag}' if req=='post-MtIuQx' else 'SSA field',tag_shift=shift,source=f'/var/tmp/kprog-tmp/xframe57/{req}/trusted_x86.bpf.packed.mir',stores=stores,reads=reads,tags=dict(tags),seconds=round(time.monotonic()-start,2))
 (R/(req+'-slot.json')).write_text(json.dumps(d,indent=1))
 print(req,'slot',slot,'stores',len(stores),'reads',len(reads),'fixed stores',sum(s['fixed_recipe'] is not None for s in stores),'constant tags',sum(len(s['tag_values'])==1 for s in stores),'entry reads',sum(r['entry_value_reaches'] for r in reads),flush=True)
run('post-MtIuQx',494,496,493,8)
run('post-6yvtCV',277,279,275,20)
