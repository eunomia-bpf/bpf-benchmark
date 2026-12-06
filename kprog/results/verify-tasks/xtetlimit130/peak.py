from pathlib import Path
import sys,re,json,importlib.util
from collections import deque
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit130')
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('shaping',W/'kprog/verifier_shaping.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
p=Path(sys.argv[1]);out=Path(sys.argv[2]);head,body=p.read_text().split('body:             |',1)
sizes={int(a):int(b) for a,b in re.findall(r'^  - \{ id: (\d+),[^\n]*type: (?:default|spill-slot),[^\n]*size: (\d+),',head,re.M)}
blocks=m.machine_blocks(body);bits={s:1<<i for i,s in enumerate(sizes)};ids=list(sizes)
refs={s:[] for s in sizes};effects={};uses={};kills={};parents={n:set() for n in blocks}
for n,b in blocks.items():
 seq=[];read=written=0
 for i,l in enumerate(b['lines']):
  for st,off in re.findall(r'%stack\.(\d+)(?:, (-?\d+))?',l):
   s=int(st)
   if s not in bits:continue
   refs[s].append(dict(block=n,index=i,instruction=l.strip(),previous=[x.strip() for x in b['lines'][max(0,i-5):i]]))
   store=l.strip().startswith('ST');width=8 if re.search(r'\b(?:STD|STD_imm|LDD)\b',l) else 4 if re.search(r'\b(?:STW32|STW_imm|LDW32)\b',l) else 0
   full=store and off=='0' and width>=sizes[s]
   bit=bits[s];seq.append((i,store,full,bit))
   if full:written|=bit
   elif not store:read|=bit & ~written
 effects[n]=seq;uses[n]=read;kills[n]=written
 for t in b['successors']:parents[t].add(n)
before=dict.fromkeys(blocks,0);after=dict(before);q=deque(blocks);queued=set(q)
while q:
 n=q.popleft();queued.remove(n);live=0
 for t in blocks[n]['successors']:live|=before[t]
 after[n]=live;incoming=uses[n]|(live & ~kills[n])
 if incoming!=before[n]:
  before[n]=incoming
  for parent in parents[n]-queued:q.append(parent);queued.add(parent)
points=[];maxcount=0;maxbytes=0
for n,seq in effects.items():
 live=after[n]
 for i,store,full,bit in reversed(seq):
  live=(live & ~bit) if full else live if store else live|bit
  count=live.bit_count();cost=sum(sizes[s] for s in sizes if live&bits[s])
  if cost>maxbytes or cost==maxbytes and count>maxcount:maxbytes=cost;maxcount=count;points=[]
  if cost==maxbytes and count==maxcount:points.append((n,i,live))
n,i,live=points[0]
result=dict(input=str(p),peak_bytes=maxbytes,peak_count=maxcount,peak_locations=len(points),block=n,index=i,instruction=blocks[n]['lines'][i].strip(),live_values=[dict(slot=s,size=sizes[s],references=refs[s]) for s in sizes if live&bits[s]],all_slots=sizes)
out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('live_values','all_slots')}));print('live slots',','.join(str(s) for s in sizes if live&bits[s]))
