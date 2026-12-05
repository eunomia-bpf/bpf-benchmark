from pathlib import Path
from collections import deque,Counter
import re,json,time
R=Path('/workspaces/kprog-raw/xframe56')
p=Path('/var/tmp/kprog-tmp/xframe54/post-MtIuQx-candidate/trusted_x86.bpf.packed.mir')
blocks={};slots=set();cur=None;body=False;defs={};first={}
with p.open() as f:
 for line_no,line in enumerate(f,1):
  if not body:
   if line.startswith('body:'):body=True
   continue
  m=re.match(r'  bb\.(\d+)[^:]*:',line)
  if m:
   cur=int(m[1]);blocks[cur]={'succ':[],'ops':[]};defs={};continue
  if cur is None:continue
  if line.strip().startswith('successors:'):
   blocks[cur]['succ']=list(map(int,re.findall(r'%bb\.(\d+)',line)));continue
  m=re.search(r'%stack\.(\d+)',line)
  if m and int(m[1])>=582:
   s=int(m[1]);slots.add(s);store=bool(re.match(r'\s*ST',line));full=bool(re.match(r'\s*(?:STD|STD_imm)\b',line));blocks[cur]['ops'].append((store,full,s,line_no))
   if s not in first:
    reg=re.search(r'\$[rw](\d+)',line)
    first[s]={'block':cur,'line':line_no,'access':line.strip(),'register_definition':defs.get(int(reg[1])) if reg else None}
  m=re.match(r'\s*(?:dead )?\$[rw](\d+) =',line)
  if m:defs[int(m[1])]=line.strip()
slots=sorted(slots);bits={s:1<<i for i,s in enumerate(slots)}
parents={b:set() for b in blocks};uses={};kills={}
for b,data in blocks.items():
 used=kill=0
 for store,full,s,_ in data['ops']:
  if full:kill|=bits[s]
  else:used |= bits[s]&~kill
 uses[b]=used;kills[b]=kill
 for c in data['succ']:parents[c].add(b)
before=dict.fromkeys(blocks,0);queue=deque(blocks);queued=set(queue);visits=0
while queue:
 b=queue.popleft();queued.remove(b);visits+=1;out=0
 for c in blocks[b]['succ']:out|=before[c]
 value=uses[b]|(out&~kills[b])
 if value!=before[b]:
  before[b]=value
  for par in parents[b]-queued:queue.append(par);queued.add(par)
peak=0;peak_at=None;peak_slots=[];live_blocks=Counter();hist=Counter();refs=Counter();stores=Counter();reads=Counter()
for b,data in blocks.items():
 live=0
 for c in data['succ']:live|=before[c]
 seen=live
 for store,full,s,line in reversed(data['ops']):
  if store:
   if full:live&=~bits[s]
   stores[s]+=1
  else:live|=bits[s];reads[s]+=1
  refs[s]+=1;seen|=live;n=live.bit_count();hist[n]+=1
  if n>peak:peak=n;peak_at={'block':b,'line':line};peak_slots=[s for s in slots if live&bits[s]]
 for s in slots:
  if seen&bits[s]:live_blocks[s]+=1
result={'method':'Backward whole-slot may-liveness over machine CFG; partial stores retain the incoming slot; textual spans are separate.',
'input':str(p),'blocks':len(blocks),'slots':len(slots),'peak_live_slots':peak,'peak_live_bytes':peak*8,'peak_at':peak_at,'peak_slots':peak_slots,'worklist_visits':visits,'histogram':dict(sorted(hist.items())),
'per_slot':[dict(slot=s,live_blocks=live_blocks[s],stores=stores[s],reads=reads[s],first=first[s]) for s in slots]}
(R/'spill-liveness.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ['per_slot','histogram','peak_slots']}))
