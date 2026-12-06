import json,re,sys,time,collections,gzip
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe81');w=Path('/var/tmp/kprog-worktrees/kprog-xframe81');sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
start=time.time();source=Path('/var/tmp/kprog-tmp/xframe79/combined.packed.mir');text=source.read_text();head,body=text.split('body:             |',1);blocks=v.machine_blocks(body);parents={n:set() for n in blocks};stores={};refs=collections.defaultdict(list)
slots=json.loads(Path('/workspaces/kprog-raw/xframe80/instruction-evidence.json').read_text())[0]['slots'];wanted=set(slots)
for n,b in blocks.items():
 for t in b['successors']:parents[t].add(n)
 for i,l in enumerate(b['lines']):
  for s in map(int,re.findall(r'%stack\.(\d+)',l)):
   if s in wanted:refs[s].append((n,i,l))
  m=re.match(r'\s*ST(?:D|W32|W|H|B)(?:_imm)? .*?, %stack\.(\d+), (\d+)',l)
  if m and int(m[1]) in wanted:stores.setdefault((n,int(m[1])),[]).append((i,l))
def trace(n,end,reg,depth=0):
 if depth>16:return {'kind':'trace_depth'}
 for i in range(end-1,-1,-1):
  l=blocks[n]['lines'][i]
  if reg<=5 and re.search(r'\b(?:CALL|JAL)\w*\b',l):return {'kind':'call_result_or_clobber','line':l.strip(),'block':n,'index':i}
  if reg not in v.register_effects(l)[1]:continue
  base={'block':n,'index':i,'line':l.strip()}
  m=re.match(r'\s*\$[rw]\d+ = (?:MOV_ri(?:_32)?|LD_imm64) (-?\d+)\b',l)
  if m:return dict(base,kind='constant',value=int(m[1]))
  m=re.match(r'\s*\$[rw]\d+ = (?:COPY|MOV_rr) (?:killed )?\$[rw](\d+)\b',l)
  if m:return trace(n,i,int(m[1]),depth+1)
  m=re.match(r'\s*\$[rw]\d+ = LD\w+ %stack\.(\d+), (-?\d+)',l)
  if m:return dict(base,kind='frame_reload',root=int(m[1]),offset=int(m[2]))
  if re.search(r'= (?:MOV_rr|ADD_ri|FI_ri).*%stack\.',l):return dict(base,kind='frame_address')
  if re.search(r'= LD\w+ ',l):return dict(base,kind='memory_load')
  m=re.match(r'\s*\$[rw]\d+ = (\w+) (?:killed )?\$[rw](\d+), (-?\d+)\b',l)
  if m:return dict(base,kind='immediate_expression',opcode=m[1],immediate=int(m[3]),source=trace(n,i,int(m[2]),depth+1))
  if 'INLINEASM' in l and '$0 = $0' in l:return trace(n,i,reg,depth+1)
  return dict(base,kind='other_definition')
 if len(parents[n])==1:
  p=next(iter(parents[n]));return trace(p,len(blocks[p]['lines']),reg,depth+1)
 return {'kind':'incoming_register','block':n,'parents':len(parents[n]),'reg':reg}
sizes={int(m[1]):int(m[2]) for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*size: (\d+)',head,re.M)}
report=[]
for slot in slots:
 queue=[(195123,170,(1<<sizes[slot])-1)];seen=set();definitions={};missing=[]
 while queue:
  n,end,remaining=queue.pop()
  if (n,end,remaining) in seen:continue
  seen.add((n,end,remaining));ds=[x for x in stores.get((n,slot),[]) if x[0]<end]
  for i,l in reversed(ds):
   op=re.match(r'\s*(ST\w+)',l)[1]
   offset=int(re.search(r'%stack\.\d+, (\d+)',l)[1]);width=8 if op.startswith('STD') else 4 if op.startswith('STW') else 2 if op.startswith('STH') else 1
   covered=remaining&(((1<<width)-1)<<offset)
   if not covered:continue
   key=n,i
   if key not in definitions:
    m=re.match(r'\s*ST\w+ (?:killed )?\$[rw](\d+),',l)
    value=trace(n,i,int(m[1])) if m else {'kind':'immediate_store','line':l.strip()}
    definitions[key]=dict(block=n,index=i,line=l.strip(),value=value,byte_mask=0)
   definitions[key]['byte_mask']|=covered;remaining&=~covered
   if not remaining:break
  if remaining:
   if not parents[n]:missing.append(dict(block=n,byte_mask=remaining))
   queue.extend((p,len(blocks[p]['lines']),remaining) for p in parents[n])
 defs=list(definitions.values())
 report.append(dict(slot=slot,reaching=defs,missing=missing,walked=len(seen),reads=sum(not x[2].lstrip().startswith('ST') for x in refs[slot]),stores=sum(x[2].lstrip().startswith('ST') for x in refs[slot]),escaped=any(not re.match(r'\s*(?:ST\w+ .*?, |(?:dead )?\$[rw]\d+ = LD\w+ )%stack\.',x[2]) for x in refs[slot])))
with gzip.open(r/'byte-classification.json.gz','wt') as f:json.dump(report,f,indent=2)
summary=dict(cells=len(report),blocks=len(blocks),reaching_definitions=sum(len(x['reaching']) for x in report),kinds=collections.Counter(y['value']['kind'] for x in report for y in x['reaching']),missing=sum(bool(x['missing']) for x in report),seconds=time.time()-start)
(r/'byte-classification-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
