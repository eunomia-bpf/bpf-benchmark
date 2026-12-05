import re
from collections import deque

def split_webs(document, v):
 head,body=document.split('body:             |',1)
 declarations={int(m[1]):m[0] for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: spill-slot, offset: 0, size: [48], alignment: [48],[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',head,re.M)}
 access=re.compile(r'\s*(?:(?:(STD|STW32) (?:killed )?\$[rw]\d+|(STD_imm|STW_imm) -?\d+), %stack\.(\d+), 0|(?:dead )?\$[rw]\d+ = (LDD|LDW32) %stack\.(\d+), 0)(?:, debug-location !\d+)?(?: :: .*)?')
 eligible=set(declarations);events={s:{} for s in eligible};blocks=v.machine_blocks(body)
 for n,b in blocks.items():
  for i,line in enumerate(b['lines']):
   refs=set(map(int,re.findall(r'%stack\.(\d+)',line)))
   if not refs:continue
   m=access.fullmatch(line)
   if not m:eligible-=refs;continue
   slot=int(m[3] or m[5])
   if slot not in events:continue
   size=int(re.search(r'size: (\d+)',declarations[slot])[1]);op=m[1] or m[2] or m[4]
   if (8 if op in ('STD','STD_imm','LDD') else 4)>size:eligible.discard(slot);continue
   store=m[3] is not None;full=store and (size==4 or op in ('STD','STD_imm'))
   events[slot].setdefault(n,[]).append((i,store,full))
 next_id=max(map(int,re.findall(r'%stack\.(\d+)|(?!)',body)))+1 if False else max(map(int,re.findall(r'\bid: (\d+)',head)))+1
 changes=[]
 parents={n:set() for n in blocks}
 for n,b in blocks.items():
  for t in b['successors']:parents[t].add(n)
 for slot in sorted(eligible):
  seq=events[slot];defs={(n,i):j+1 for j,(n,i) in enumerate((n,i) for n,rows in seq.items() for i,store,full in rows if store)}
  if len(defs)<2:continue
  uf=list(range(len(defs)+1))
  def root(x):
   while uf[x]!=x:uf[x]=uf[uf[x]];x=uf[x]
   return x
  def merge(values):
   values=list(values)
   for x in values[1:]:uf[root(x)]=root(values[0])
  incoming={n:(set(),set()) for n in blocks};outgoing={n:(set(),set()) for n in blocks};entry=next(iter(blocks));queue=deque(blocks);queued=set(queue)
  while queue:
   n=queue.popleft();queued.remove(n)
   low=set().union(*(outgoing[p][0] for p in parents[n]));high=set().union(*(outgoing[p][1] for p in parents[n]))
   if n==entry or not parents[n]:low.add(0);high.add(0)
   incoming[n]=(low.copy(),high.copy())
   for i,store,full in seq.get(n,[]):
    if store:
     low={defs[n,i]}
     if full:high=low.copy()
   state=(low,high)
   if state!=outgoing[n]:
    outgoing[n]=state
    for t in set(blocks[n]['successors'])-queued:queue.append(t);queued.add(t)
  at={}
  for n in blocks:
   low,high=(x.copy() for x in incoming[n])
   for i,store,full in seq.get(n,[]):
    if store:
     low={defs[n,i]}
     if full:high=low.copy()
     at[n,i]=defs[n,i]
    else:
     values=low | high if ' = LDD ' in blocks[n]['lines'][i] else low
     merge(values);at[n,i]=next(iter(values),0)
  if root(0)!=0 or any(root(x)==root(0) for x in defs.values()):continue
  groups={root(x) for x in defs.values()}
  if len(groups)<2:continue
  ids={min(groups):slot}
  for group in sorted(groups):
   if group in ids:continue
   ids[group]=next_id;next_id+=1
   head=head.replace(declarations[slot],declarations[slot]+declarations[slot].replace('id: '+str(slot)+',','id: '+str(ids[group])+',',1),1)
  for (n,i),value in at.items():
   target=ids.get(root(value),slot);blocks[n]['lines'][i]=re.sub(r'%stack\.'+str(slot)+r'\b','%stack.'+str(target),blocks[n]['lines'][i])
  changes.append(dict(slot=slot,webs=len(groups)))
 body='\n'+'\n'.join(b['label']+'\n'+'\n'.join(b['lines']) for b in blocks.values())+'\n'
 return head+'body:             |'+body,changes
