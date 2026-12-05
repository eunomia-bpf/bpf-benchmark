from pathlib import Path
from collections import deque,Counter
import re,json,time
OUT=Path('/workspaces/kprog-raw/xframe49')
for d in Path('/var/tmp/kprog-tmp/xframe48').iterdir():
 start=time.time();p=d/'generated/trusted_x86.bpf.packed.mir';slots={};blocks={};body=False;cur=None
 for line in p.open():
  if 'body:             |' in line:body=True;continue
  if not body:
   m=re.search(r'  - \{ id: (\d+), name: (.*?), type: ([^,]+), offset: .*?size: (\d+), alignment: (\d+)',line)
   if m:slots[int(m[1])]=dict(id=int(m[1]),name=m[2],type=m[3],size=int(m[4]),alignment=int(m[5]),reads=0,writes=0,address=0)
   continue
  m=re.match(r'  bb\.(\d+)[^:]*:',line)
  if m:cur=int(m[1]);blocks[cur]=dict(succ=[],ops=[],uses=0,kills=0);continue
  if cur is None:continue
  b=blocks[cur]
  if line.strip().startswith('successors:'):b['succ']=list(map(int,re.findall(r'%bb\.(\d+)',line)))
  refs=set(map(int,re.findall(r'%stack\.(\d+)',line)))
  if not refs:continue
  text=line.split('::',1)[0];op=re.search(r'\b(STD_imm|STW_imm|STB_imm|STH_imm|STD|STW32|STB32|STH32|LDD|LDW32|LDB32|LDH32)\b',text)
  for s in refs:
   slot=slots[s];bit=1<<s;store=bool(op and op[1].startswith('ST'));width=(8 if op[1].startswith(('STD','LDD')) else 4 if op[1].startswith(('STW','LDW')) else 2 if op[1].startswith(('STH','LDH')) else 1) if op else 0
   full=store and width==slot['size'] and bool(re.search(r'%stack\.'+str(s)+r', 0\b',text))
   slot['writes' if store else 'reads' if op else 'address']+=1
   # Address-referenced cells are excluded from pressure evidence and retain identity.
   b['ops'].append((s,store,full))
   if full:b['kills']|=bit
   elif not store and not (b['kills']&bit):b['uses']|=bit
 address={s for s,x in slots.items() if x['address']};eligible=set(slots)-address;mask=sum(1<<s for s in eligible)
 parents={n:[] for n in blocks}
 for n,b in blocks.items():
  for c in b['succ']:parents[c].append(n)
 before={n:0 for n in blocks};queue=deque(blocks);queued=set(queue);visits=0
 while queue:
  n=queue.popleft();queued.remove(n);visits+=1;b=blocks[n];live=0
  for c in b['succ']:live|=before[c]
  inc=(b['uses']|(live&~b['kills']))&mask
  if inc!=before[n]:
   before[n]=inc
   for parent in parents[n]:
    if parent not in queued:queue.append(parent);queued.add(parent)
 def cells(bits):return [s for s in eligible if bits&(1<<s)]
 peak=dict(bytes=0,slots=[],block=None,operation=None)
 def observe(bits,n,i):
  ss=cells(bits);size=sum(slots[s]['size'] for s in ss)
  if size>peak['bytes']:peak.update(bytes=size,slots=ss,block=n,operation=i)
 for n,b in blocks.items():
  live=0
  for c in b['succ']:live|=before[c]
  observe(live,n,'exit')
  for i in range(len(b['ops'])-1,-1,-1):
   s,store,full=b['ops'][i];bit=1<<s
   if s not in eligible:continue
   if full:live&=~bit
   elif not store:live|=bit
   observe(live,n,i)
 rec=dict(request=d.name[-11:],source=str(p),blocks=len(blocks),slots=list(slots.values()),declared_bytes=sum(x['size'] for x in slots.values()),address_slots=sorted(address),eligible=len(eligible),peak=peak,entry_live=cells(before[next(iter(blocks))]),liveness_visits=visits,seconds=round(time.time()-start,1))
 (OUT/(rec['request']+'-pressure.json')).write_text(json.dumps(rec,indent=2));print(rec['request'], 'declared',rec['declared_bytes'],'eligible',rec['eligible'],'peak-live-bytes',peak['bytes'],'peak-cells',len(peak['slots']),'address',sorted(address),'seconds',rec['seconds'],flush=True)
(OUT/'pressure.exit').write_text('0\n')
