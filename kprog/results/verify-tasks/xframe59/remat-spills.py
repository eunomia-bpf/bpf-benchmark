from pathlib import Path
from collections import deque,defaultdict
import re,json,sys
B=re.compile(r'^  bb\.(\d+)'); SLOT=re.compile(r'%stack\.(\d+)\b'); IR=re.compile(r'%ir\.([\w.]+)'); DEST=re.compile(r'^(?:dead )?(\$r\d+) = (.*)')
def remat(text,cells):
 head,body=text.split('body:             |',1);lines=body.splitlines();blocks={};order=[];current=None;mapping=defaultdict(set)
 for i,l in enumerate(lines):
  m=B.match(l)
  if m:current=int(m[1]);blocks[current]=dict(lines=[],succ=[]);order.append(current)
  if current is not None:
   blocks[current]['lines'].append(i)
   if l.strip().startswith('successors:'):blocks[current]['succ']=[int(x) for x in re.findall(r'%bb\.(\d+)',l)]
  slots=SLOT.findall(l);irs=IR.findall(l)
  if len(slots)==1 and len(irs)==1:mapping[irs[0]].add(int(slots[0]))
 selected={int(x) for x in re.findall(r'- \{ id: (\d+),.*?type: spill-slot,',head)}
 recipes=[];intern={};events=defaultdict(lambda:defaultdict(list));banned=set()
 def recipe(ops):
  ops=tuple(ops)
  if ops not in intern:intern[ops]=len(recipes);recipes.append(ops)
  return intern[ops]
 for bid in order:
  regs={}
  for i in blocks[bid]['lines']:
   t=lines[i].strip().split(', debug-location')[0].split(' :: ')[0];m=DEST.match(t);value=None
   if m:
    dst,op=m.groups();clean=re.sub(r'\b(?:killed|renamable) ','',op)
    if re.fullmatch(r'(?:MOV_ri|LD_imm64) (?:-?\d+|@[\w.$]+(?: [+-] \d+)?)',clean):value=(clean,)
    else:
     a=re.fullmatch(r'(?:MOV_rr|COPY) (\$r\d+)',clean)
     if a:value=regs.get(a[1])
     a=re.fullmatch(r'(ADD_ri|SUB_ri) (\$r\d+), (-?\d+)',clean)
     if a and a[2] in regs:value=regs[a[2]]+(a[1]+' {dst}, '+a[3],)
    regs.pop(dst,None)
    if value is not None:regs[dst]=value
   wdef=re.match(r'^(?:dead )?\$w(\d+) = ',t)
   if wdef:regs.pop('$r'+wdef[1],None)
   for reg in re.findall(r'implicit-def (?:dead )?\$[rw](\d+)',t):regs.pop('$r'+reg,None)
   if 'INLINEASM' in t:regs.clear()
   if t.startswith(('JAL ','JALX ')):
    for reg in list(regs):
     if int(reg[2:])<=5:regs.pop(reg)
   touched=set(map(int,SLOT.findall(t)))&selected
   if not touched:continue
   a=re.fullmatch(r'(?:dead )?(\$r\d+) = LDD %stack\.(\d+), 0',t)
   if a and int(a[2]) in selected:events[int(a[2])][bid].append(('load',i,a[1]));continue
   a=re.fullmatch(r'STD (?:killed )?(\$r\d+), %stack\.(\d+), 0',t)
   if a and int(a[2]) in selected:
    ops=regs.get(a[1]);events[int(a[2])][bid].append(('store',i,recipe(ops) if ops is not None else -1));continue
   a=re.fullmatch(r'STD_imm (-?\d+), %stack\.(\d+), 0',t)
   if a and int(a[2]) in selected:
    events[int(a[2])][bid].append(('store',i,recipe(('MOV_ri '+a[1],))));continue
   banned|=touched
 changes={};removed=set();records=[]
 preds=defaultdict(list)
 for b in order:
  for s in blocks[b]['succ']:preds[s].append(b)
 for slot in sorted(selected-banned):
  ev=events[slot];last={b:next((v for kind,i,v in reversed(e) if kind=='store'),None) for b,e in ev.items()}
  state={};out={};queue=deque([order[0]]);queued={order[0]}
  while queue:
   b=queue.popleft();queued.discard(b);incoming=-1 if b==order[0] else -2
   for p in preds[b]:
    v=out.get(p,-2)
    if incoming==-2:incoming=v
    elif v!=-2 and v!=incoming:incoming=-1
   state[b]=incoming;new=last.get(b)
   if new is None:new=incoming
   if out.get(b,-2)==new:continue
   out[b]=new
   for s in blocks[b]['succ']:
    if s not in queued:queue.append(s);queued.add(s)
  total=0;replaced=0;stores=[]
  for b,e in ev.items():
   val=state.get(b,-2)
   for kind,i,v in e:
    if kind=='store':val=v;stores.append(i)
    else:
     total+=1
     if val>=0:
      ops=recipes[val];dst=v;new=[]
      for j,op in enumerate(ops):new.append('    '+dst+' = '+op.format(dst=dst))
      changes[i]='\n'.join(new);replaced+=1
  if total and total==replaced:
   removed.add(slot)
   for i in stores:changes[i]=''
  records.append(dict(slot=slot,loads=total,rematerialized_reads=replaced,removed_cell=slot in removed))
 for slot in removed:
  head,n=re.subn(r'^  - \{ id: '+str(slot)+r',.*?\}\n','',head,flags=re.M|re.S)
  if n!=1:raise ValueError(('frame declaration',slot,n))
 return head+'body:             |'+'\n'.join(changes.get(i,l) for i,l in enumerate(lines)),dict(cells=len(selected),banned_slots=sorted(banned),reads_replaced=sum(x['rematerialized_reads'] for x in records),cells_removed=len(removed),slots=records)
