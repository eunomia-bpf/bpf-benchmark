from pathlib import Path
from collections import defaultdict,deque,Counter
import re,json,time,sys
R=Path('/workspaces/kprog-raw/xframe60'); S=Path('/var/tmp/kprog-tmp/xframe60')
B=re.compile(r'^  bb\.(\d+)'); SLOT=re.compile(r'%stack\.(\d+)\b')
def run(post):
 start=time.monotonic();src=Path('/var/tmp/kprog-tmp/xframe59')/(post+'.mir');text=src.read_text();head,body=text.split('body:             |',1);lines=body.splitlines();blocks={};order=[];cur=None;events={};banned=set();allslots=set(map(int,SLOT.findall(body)))
 targets={x['slot'] for x in json.loads((Path('/workspaces/repository/kprog/results/verify-tasks/xframe59')/(post+'-frame-cells.json')).read_text()) if x['category']=='local_ptr'}
 for i,line in enumerate(lines):
  m=B.match(line)
  if m:cur=int(m[1]);blocks[cur]={'lines':[],'succ':[]};order.append(cur)
  if cur is None:continue
  blocks[cur]['lines'].append(i);t=line.strip().split(', debug-location')[0].split(' :: ')[0];t=re.sub(r'\b(?:killed|renamable|dead) ','',t)
  if t.startswith('successors:'):blocks[cur]['succ']=[int(x) for x in re.findall(r'%bb\.(\d+)',t)]
  touched=set(map(int,SLOT.findall(t)));ev=None
  m=re.fullmatch(r'(\$r\d+) = LDD %stack\.(\d+), 0',t)
  if m:ev=('copy',m[1],'s'+m[2],'load',int(m[2]))
  m=re.fullmatch(r'STD (\$r\d+), %stack\.(\d+), 0',t)
  if m:ev=('copy','s'+m[2],m[1],'store',int(m[2]))
  m=re.fullmatch(r'(\$r\d+) = (?:MOV_rr|COPY) (\$r\d+)',t)
  if m:ev=('copy',m[1],m[2],None,None)
  m=re.fullmatch(r'STD_imm -?\d+, %stack\.(\d+), 0',t)
  if m:ev=('kill','s'+m[1],None,'store',int(m[1]))
  m=re.fullmatch(r'(\$r\d+) = (ADD_ri|SUB_ri) (\$r\d+), (-?\d+)',t)
  if m:ev=('copy',m[1],(m[3],int(m[4])*(1 if m[2]=='ADD_ri' else -1)),None,None)
  if touched and ev is None:banned|=touched
  if ev:events[i]=[ev]
  else:
   kills=[];m=re.match(r'\$[rw](\d+) = ',t)
   if m:kills.append('$r'+m[1])
   kills+=['$r'+x for x in re.findall(r'implicit-def \$[rw](\d+)',t)]
   if t.startswith(('JAL ','JALX ')):kills+=['$r'+str(x) for x in range(6)]
   if 'INLINEASM' in t:kills+=['$r'+str(x) for x in range(10)]
   kills+=['s'+str(x) for x in touched]
   events[i]=[('kill',v,None,None,None) for v in set(kills)]
 valid=allslots-banned;names=['$r'+str(x) for x in range(11)]+['s'+str(x) for x in sorted(valid)];idx={v:i for i,v in enumerate(names)};N=len(names);ident=tuple((1<<i,0) for i in range(N));pred=defaultdict(list)
 for b in order:
  for s in blocks[b]['succ']:pred[s].append(b)
 def members(bits):
  while bits:
   bit=bits&-bits;yield bit.bit_length()-1;bits-=bit
 def wrap(x):return (x+(1<<63))%(1<<64)-(1<<63)
 def kill(st,v):
  bit=1<<v;remaining=st[v][0]&~bit
  if remaining:
   first=(remaining&-remaining).bit_length()-1;origin=st[first][1]
   for x in members(remaining):st[x]=(remaining,wrap(st[x][1]-origin))
  st[v]=(bit,0)
 def transfer(st,i):
  for kind,d,s,access,slot in events.get(i,[]):
   if d not in idx:continue
   delta=0
   if isinstance(s,tuple):s,delta=s
   di=idx[d]
   if kind=='kill' or s not in idx:kill(st,di);continue
   si=idx[s]
   if di==si:
    if not delta:continue
    old=st[si];others=list(members(old[0]&~(1<<di)))
    if not others:continue
    anchor=others[0];delta=wrap(old[1]-st[anchor][1]+delta);kill(st,di);si=anchor
   else:kill(st,di)
   group=st[si][0]|(1<<di);newweight=wrap(st[si][1]+delta);origin=newweight if di==(group&-group).bit_length()-1 else 0
   for x in members(group):st[x]=(group,wrap((newweight if x==di else st[x][1])-origin))
 def meet(ins):
  result=[]
  for v in range(N):
   bits=ins[0][v][0]
   for other in ins[1:]:bits &= other[v][0]
   selected=0
   for x in members(bits):
    difference=wrap(ins[0][x][1]-ins[0][v][1])
    if all(wrap(other[x][1]-other[v][1])==difference for other in ins[1:]):selected|=1<<x
   first=(selected&-selected).bit_length()-1
   result.append((selected,wrap(ins[0][v][1]-ins[0][first][1])))
  return result
 incoming={};out={};queue=deque([order[0]]);queued={order[0]};iterations=0
 while queue:
  b=queue.popleft();queued.discard(b);ins=[out[p] for p in pred[b] if p in out]
  if b==order[0]:ins.append(ident)
  if not ins:continue
  st=meet(ins)
  incoming[b]=tuple(st)
  for i in blocks[b]['lines']:transfer(st,i)
  new=tuple(st);iterations+=1
  if out.get(b)==new:continue
  out[b]=new
  for s in blocks[b]['succ']:
   if s not in queued:queue.append(s);queued.add(s)
 reads=defaultdict(list);stores=defaultdict(list)
 for b in order:
  if b not in incoming:continue
  st=list(incoming[b])
  for i in blocks[b]['lines']:
   for kind,d,s,access,slot in events.get(i,[]):
    if access=='load' and slot in valid:
     alternatives=[(int(names[x][1:]),wrap(st[idx['s'+str(slot)]][1]-st[x][1])) for x in members(st[idx['s'+str(slot)]][0]) if names[x].startswith('s') and names[x]!='s'+str(slot)]
     reads[slot].append((i,alternatives))
    if access=='store':stores[slot].append(i)
   transfer(st,i)
 retained=set(valid);removed=set();groups=[];changes={};protected=set()
 for target in sorted(targets & valid, key=lambda s:len(reads[s])):
  if target in protected or not reads[target]:continue
  choices=[{x for x,offset in a if x in retained-{target} and -(1<<31)<=offset<(1<<31)} for i,a in reads[target]]
  if not all(choices):continue
  retained.remove(target);removed.add(target);used=Counter()
  for (i,alternatives),available in zip(reads[target],choices):
   base=min(available);protected.add(base);offset=dict(alternatives)[base];changes[i]=SLOT.sub('%stack.'+str(base),lines[i]);used[str((base,offset))]+=1
   if offset:
    dst=re.search(r'(\$r\d+) = LDD',lines[i])[1];changes[i]+=chr(10)+'    '+dst+' = ADD_ri '+dst+', '+str(offset)
  for i in stores[target]:changes[i]=''
  groups.append(dict(eliminated_slot=target,reads=len(reads[target]),base_read_counts=dict(used),offset_kind='constant signed 32-bit'))
 for slot in removed:
  head,n=re.subn(r'^  - \{ id: '+str(slot)+r',.*?\}\n','',head,flags=re.M|re.S)
  if n!=1:raise ValueError(('declaration',slot,n))
 candidate=head+'body:             |'+'\n'.join(changes.get(i,l) for i,l in enumerate(lines))+'\n';dst=S/(post+'-affine.mir');dst.write_text(candidate)
 record=dict(request=post,source=str(src),candidate=str(dst),analysis_seconds=round(time.monotonic()-start,2),blocks=len(order),iterations=iterations,eligible_pointer_slots=len(targets&valid),banned_pointer_slots=sorted(targets&banned),sharing_read_sites=sum(bool(a) for s in targets for i,a in reads[s]),total_pointer_reads=sum(len(reads[s]) for s in targets),removed_slots=sorted(removed),groups=groups,read_coverage=[dict(slot=s,reads=len(reads[s]),shared_reads=sum(bool(a) for i,a in reads[s]),all_read_base_intersection=sorted(set.intersection(*(set(a) for i,a in reads[s]))) if reads[s] else []) for s in sorted(targets)])
 (R/(post+'-affine.json')).write_text(json.dumps(record,indent=2)+'\n')
 print(post,'eligible',record['eligible_pointer_slots'],'shared reads',record['sharing_read_sites'],'of',record['total_pointer_reads'],'removed',len(removed),'groups',len(groups),'seconds',record['analysis_seconds'],flush=True)
for post in sys.argv[1:] or ['post-MtIuQx','post-6yvtCV']:run(post)
