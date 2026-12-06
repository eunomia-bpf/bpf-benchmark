from pathlib import Path
import json,collections,bisect,hashlib
R=Path('/workspaces/kprog-raw/aframe188'); P=Path('/workspaces/kprog-raw/aframe185')
M=json.loads((P/'source-map.json').read_text()); raw=json.loads((P/'bytecode.json').read_text()); B=[raw[str(i)] for i in range(M['main_size'])]
rows=sorted([r for r in M['allrows'] if r['section']!='.text'],key=lambda r:r['B']); offs=[r['B'] for r in rows]
def source(pc):
 r=rows[bisect.bisect_right(offs,pc)-1];return {k:r.get(k) for k in ['P','native','line','text']}
def succ(pc):
 i=B[pc];op=i['op'];cl=op&7;j=op&240
 if cl in (5,6):
  if j==144:return []
  if j==0:return [pc+1+(i['imm'] if cl==6 else i['off'])]
  if j!=128:return [pc+1,pc+1+i['off']]
 return [pc+(2 if op==24 else 1)]
S=[[x for x in succ(pc) if 0<=x<len(B)] for pc in range(len(B))]
def transfer(pc,st):
 st=list(st);i=B[pc];op=i['op'];cl=op&7;d=i['dst'];s=i['src'];val=st[s] if op&8 else ('const',i['imm'])
 if cl in (0,1):st[d]=('const',i['imm']) if op==24 and not i['src'] and B[pc+1]['imm']==0 else None
 elif cl in (4,7):
  j=op&240
  if j==176:st[d]=val
  elif j in (0,16) and st[d] and val and val[0]=='const':st[d]=(st[d][0],st[d][1]+val[1]*(1 if j==0 else -1))
  else:st[d]=None
  if cl==4 and st[d]:st[d]=('const',st[d][1]&0xffffffff) if st[d][0]=='const' else None
 elif cl in (5,6) and op&240==128:st[:6]=[None]*6
 return tuple(st)
start=8123;initial=tuple([None]*10+[('fp',0)]); states={start:initial};q=collections.deque([start]);iterations=0
while q:
 pc=q.popleft();iterations+=1;out=transfer(pc,states[pc])
 for n in S[pc]:
  if n not in states:states[n]=out;q.append(n);continue
  joined=tuple(a if a==b else None for a,b in zip(states[n],out))
  if joined!=states[n]:states[n]=joined;q.append(n)
W={0:4,8:2,16:1,24:8};effects={};helpers=[]
for pc,st in states.items():
 i=B[pc];op=i['op'];cl=op&7;read=set();write=set()
 if cl in (1,2,3):
  base=st[i['src'] if cl==1 else i['dst']]
  if base and base[0]=='fp':
   mem=set(range(base[1]+i['off'],base[1]+i['off']+W[op&24]));(read if cl==1 else write).update(mem)
 if cl in (5,6) and op&240==128 and not i['src'] and i['imm'] in (4,16,112,113):
  dst,sz=st[1],st[2]
  if dst and dst[0]=='fp' and sz and sz[0]=='const' and 0<sz[1]<=512:
   write.update(range(dst[1],dst[1]+sz[1]));helpers.append(dict(B=pc,helper=i['imm'],destination=dst[1],bytes=sz[1],source=source(pc)))
 effects[pc]=(read,write)
result=[]
for slot in [-16,-312,-320,-376,-192]:
 todo=collections.deque([(start,255)]);seen=set();reads={};kills={}
 while todo:
  pc,mask=todo.popleft()
  if (pc,mask) in seen:continue
  seen.add((pc,mask));rr,ww=effects[pc]
  readmask=sum(1<<j for j in range(8) if slot+j in rr)&mask
  if readmask:reads[pc]=reads.get(pc,0)|readmask
  killmask=sum(1<<j for j in range(8) if slot+j in ww)&mask
  if killmask:kills[pc]=kills.get(pc,0)|killmask
  remain=mask&~(readmask|killmask)
  if remain:todo.extend((n,remain) for n in S[pc])
 result.append(dict(field='fp'+str(slot),first_entry_byte_reads=[dict(B=pc,entry_byte_mask=hex(mask),instruction=B[pc],source=source(pc)) for pc,mask in sorted(reads.items())],first_byte_definitions=[dict(B=pc,entry_byte_mask=hex(mask),instruction=B[pc],source=source(pc)) for pc,mask in sorted(kills.items())],states=len(seen)))
out=dict(source_commit=M['source_commit'],B=M['B'],B_sha256=M['sha256'],entry=start,method='Per-byte forward paths on retained B CFG; constant register propagation resolves frame aliases and fixed-size output helper writes; unknown aliases and pseudo-call bodies remain unproved.',fixedpoint_iterations=iterations,reachable_instructions=len(states),output_helpers=helpers,fields=result)
(R/'byte-lifetimes.json').write_text(json.dumps(out,indent=2)+'\n')
for f in result:print(f['field'],'entry reads',[(r['B'],r['entry_byte_mask']) for r in f['first_entry_byte_reads'][:8]],'total',len(f['first_entry_byte_reads']),'definitions',len(f['first_byte_definitions']))
print('reachable',len(states),'fixedpoint',iterations,'output helpers',len(helpers))
# Independent backward bit-liveness equations check the forward path results.
backchecks={};pred=collections.defaultdict(list)
for pc in states:
 for n in S[pc]:pred[n].append(pc)
for slot in [-16,-312,-320,-376,-192]:
 live={pc:0 for pc in states};queue=collections.deque(states);inq=set(states)
 while queue:
  pc=queue.popleft();inq.discard(pc);read,write=effects[pc]
  rd=sum(1<<j for j in range(8) if slot+j in read);wr=sum(1<<j for j in range(8) if slot+j in write)
  successor=0
  for n in S[pc]:successor|=live[n]
  new=rd|(successor&~wr)
  if new!=live[pc]:
   live[pc]=new
   for n in pred[pc]:
    if n not in inq:queue.append(n);inq.add(n)
 forward=0
 for row in next(f for f in result if f['field']=='fp'+str(slot))['first_entry_byte_reads']:forward|=int(row['entry_byte_mask'],16)
 assert forward==live[start],(slot,forward,live[start])
 backchecks['fp'+str(slot)]=hex(live[start])
unknown=[];pseudocalls=[]
for pc,st in states.items():
 i=B[pc];cl=i['op']&7
 if cl in (1,2,3) and st[i['src'] if cl==1 else i['dst']] is None:unknown.append(pc)
 if cl in (5,6) and i['op']&240==128 and i['src']:pseudocalls.append(pc)
out['backward_entry_masks']=backchecks;out['unknown_memory_base_instructions']=sorted(unknown);out['pseudo_calls']=sorted(pseudocalls)
(R/'byte-lifetimes.json').write_text(json.dumps(out,indent=2)+'\n')
print('backward check',backchecks,'unknown memory bases',len(unknown),'pseudo calls',len(pseudocalls))
