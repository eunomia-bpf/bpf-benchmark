"""Measure direct MIR frame-byte liveness and entry-read witnesses."""
from pathlib import Path
from collections import deque,Counter
import re,json,sys,time
WIDTH={'STD':8,'STD_imm':8,'STW32':4,'STW_imm':4,'STH32':2,'STH_imm':2,'STB32':1,'STB_imm':1,'LDD':8,'LDW32':4,'LDH32':2,'LDB32':1}
OP=re.compile(r'\b('+'|'.join(WIDTH)+r')\b')
REF=re.compile(r'%stack\.(\d+)(?:\.[\w.]+)?, (-?\d+)')
def analyze(p):
 start=time.time();slots={};blocks={};cur=None;body=False;excluded=set()
 for line in p.open():
  if 'body:             |' in line:body=True;continue
  if not body:
   m=re.search(r'  - \{ id: (\d+), name: (.*?), type: ([^,]+), offset: .*?size: (\d+), alignment: (\d+)',line)
   if m:slots[int(m[1])]=dict(id=int(m[1]),size=int(m[4]),alignment=int(m[5]),access=Counter(),stores=Counter())
   continue
  m=re.match(r'  bb\.(\d+)[^:]*:',line)
  if m:cur=int(m[1]);blocks[cur]=dict(succ=[],ops=[]);continue
  if cur is None:continue
  if line.strip().startswith('successors:'):blocks[cur]['succ']=list(map(int,re.findall(r'%bb\.(\d+)',line)))
  refs=set(map(int,re.findall(r'%stack\.(\d+)',line)))
  if not refs:continue
  text=line.split('::',1)[0];op=OP.search(text);ref=REF.search(text)
  if not op or not ref or len(refs)!=1 or 'atomic' in line:
   excluded|=refs;continue
  s,off=int(ref[1]),int(ref[2]);w=WIDTH[op[1]]
  if s not in slots or off<0 or off+w>slots[s]['size']:excluded.add(s);continue
  store=op[1].startswith('ST')
  slots[s]['access'][(store,off,w)]+=1
  if store:
   src=text[:ref.start()].strip().rstrip(',')
   slots[s]['stores'][src]+=1
  blocks[cur]['ops'].append((s,off,w,store,text.strip()))
 eligible=set(slots)-excluded;starts={};pos=0
 for s in sorted(eligible):starts[s]=pos;pos+=slots[s]['size']
 parents={n:[] for n in blocks}
 for n,b in blocks.items():
  ops=[];use=kill=0
  for s,o,w,store,text in b['ops']:
   if s not in eligible:continue
   mask=((1<<w)-1)<<(starts[s]+o);rd=0 if store else mask;wr=mask if store else 0
   use|=rd&~kill;kill|=wr;ops.append((s,rd,wr,text))
  b.update(ops=ops,use=use,kill=kill)
  for c in b['succ']:parents[c].append(n)
 before={n:0 for n in blocks};queue=deque(blocks);queued=set(queue);visits=0
 while queue:
  n=queue.popleft();queued.remove(n);b=blocks[n];live=0;visits+=1
  for c in b['succ']:live|=before[c]
  inc=b['use']|(live&~b['kill'])
  if inc!=before[n]:
   before[n]=inc
   for a in parents[n]:
    if a not in queued:queue.append(a);queued.add(a)
 peak=dict(bytes=0,block=None,operation=None,mask=0)
 def observe(bits,n,i):
  size=bits.bit_count()
  if size>peak['bytes']:peak.update(bytes=size,block=n,operation=i,mask=bits)
 for n,b in blocks.items():
  live=0
  for c in b['succ']:live|=before[c]
  observe(live,n,'exit')
  for i in range(len(b['ops'])-1,-1,-1):
   _,rd,wr,_=b['ops'][i];live=(live&~wr)|rd;observe(live,n,i)
 def ranges(mask,s):
  return [i for i in range(slots[s]['size']) if mask&(1<<(starts[s]+i))]
 entry=next(iter(blocks));entry_mask=before[entry];details=[]
 for s in sorted(eligible):
  live=ranges(peak['mask'],s);incoming=ranges(entry_mask,s)
  if not live and not incoming:continue
  d=dict(id=s,size=slots[s]['size'],peak_live_bytes=live,entry_live_bytes=incoming,access=[dict(store=k[0],offset=k[1],width=k[2],count=v) for k,v in sorted(slots[s]['access'].items())],store_operands=slots[s]['stores'].most_common(3))
  if incoming:
   bit=1<<(starts[s]+incoming[0]);todo=deque([(entry,0)]);seen={entry}
   while todo:
    n,depth=todo.popleft();written=False
    for i,(_,rd,wr,text) in enumerate(blocks[n]['ops']):
     if rd&bit:d['entry_read_witness']=dict(block=n,operation=i,path_blocks=depth+1,instruction=text);break
     if wr&bit:written=True;break
    else:
     for c in blocks[n]['succ']:
      if c not in seen:seen.add(c);todo.append((c,depth+1))
     continue
    if 'entry_read_witness' in d:break
    if written:continue
  details.append(d)
 del peak['mask']
 return dict(source=str(p),blocks=len(blocks),eligible_slots=len(eligible),excluded_slots=sorted(excluded),peak=peak,entry_live_bytes=entry_mask.bit_count(),entry_live_cells=sum(bool(ranges(entry_mask,s)) for s in eligible),cells=details,liveness_visits=visits,seconds=round(time.time()-start,2))
if __name__=='__main__':
 for name in sys.argv[1:]:
  p=Path(name);r=analyze(p);post=next((s for s in p.parts if 'post-' in s),'fixture')
  out=Path('/workspaces/kprog-raw/xframe50')/(post[-11:]+'-byte-pressure.json')
  out.write_text(json.dumps(r,indent=2))
  print(post[-11:],'byte-peak',r['peak']['bytes'],'entry-bytes',r['entry_live_bytes'],'entry-cells',r['entry_live_cells'],'output',str(out),flush=True)
