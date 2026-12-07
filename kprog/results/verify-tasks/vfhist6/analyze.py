import sys,re,json,gzip,subprocess,hashlib
from pathlib import Path
from collections import deque,Counter
TASK=Path('/workspaces/kprog-raw/vfhist6')
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist6/kprog')
from verifier_shaping import machine_blocks
p=next(Path('/var/tmp/kprog-tmp/vfhist6').rglob('*.packed.mir'))
framed=Path('/var/tmp/kprog-tmp/vfhist6/final.frame.mir')
subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(framed)],stdin=subprocess.DEVNULL,check=True)
text=p.read_text();after=framed.read_text()
source=p.with_suffix('.c')
source=next(p.parent.glob('trusted_x86.bpf.c'))
srclines=source.read_text().splitlines();native={};pc='entry'
for i,line in enumerate(srclines,1):
 m=re.fullmatch(r'x86_l_([0-9a-f]+):',line)
 if m:pc='0x'+m[1]
 native[i]=pc
locations={int(n):value for n,value in re.findall(r'!(\d+) = (!DILocation\([^\n]+)',text)}
metadata={}
for n in locations:
 chain=[];current=n
 while current in locations:
  value=locations[current];chain.append(current)
  parent=re.search(r'inlinedAt: !(\d+)',value)
  if not parent:break
  current=int(parent[1]);assert current not in chain
 metadata[n]=int(re.search(r'line: (\d+)',locations[chain[-1]])[1])
objects=lambda h:list(re.finditer(r'  - \{ id: (\d+),.*?type: ([\w-]+), offset: (-?\d+), size: (\d+),.*?\}',h,re.S))
a=next(d for d in text.split('\n---\n') if 'body:             |' in d)
b=next(d for d in after.split('\n---\n') if 'body:             |' in d)
head,body=a.split('body:             |',1);fhead=b.split('body:             |',1)[0]
old,new=objects(head),objects(fhead);assert len(old)==len(new)
slots={int(x[1]):dict(kind=x[2],size=int(x[4]),offset=int(y[3]),framed_id=int(y[1])) for x,y in zip(old,new)}
byte={};total=0
for slot,info in slots.items():
 byte[slot]=[1<<(total+i) for i in range(info['size'])];total+=info['size']
def bm(slot,off=0,width=None):
 if width is None:width=slots[slot]['size']
 assert off>=0 and off+width<=slots[slot]['size'],(slot,off,width)
 return sum(byte[slot][off:off+width])
def describe(mask):
 return [dict(object=s,kind=info['kind'],offset=info['offset'],live_bytes=(mask & bm(s)).bit_count(),size=info['size']) for s,info in slots.items() if mask & bm(s)]
def location(line,fallback=None):
 m=re.search(r'debug-location !(\d+)',line)
 ln=metadata.get(int(m[1])) if m else fallback
 return dict(source_line=ln,native_pc=native.get(ln),source_statement=srclines[ln-1].strip() if ln is not None and 0 < ln <= len(srclines) else None)
blocks=machine_blocks(body);parents={n:set() for n in blocks};effects={};uses={};kills={};unknown=[];accesses={s:[] for s in slots};point_locations={}
for n,block in blocks.items():
 seq=[];read=written=0;last=None
 for j,line in enumerate(block['lines']):
  if location(line)['source_line'] is not None:last=location(line)['source_line']
  code=line.split(' :: ',1)[0]
  if code.lstrip().startswith(('DBG_','LIFETIME_')):continue
  refs=set(map(int,re.findall(r'%stack\.(\d+)',code)))
  if not refs:continue
  load=re.search(r'= (LDD|LDW32|LDH32|LDB32|LDH|LDB) %stack\.(\d+)(?:\.[\w.]+)?, (-?\d+)',code)
  store=re.search(r'\b(STD|STD_imm|STW32|STW_imm|STH32|STH|STH_imm|STB32|STB|STB_imm) .*?, %stack\.(\d+)(?:\.[\w.]+)?, (-?\d+)',code)
  match=load or store
  if match:
   op,s,o=match.groups();s=int(s);o=int(o)
   width=8 if op in ('LDD','STD','STD_imm') else 4 if op in ('LDW32','STW32','STW_imm') else 2 if op in ('LDH32','LDH','STH32','STH','STH_imm') else 1
   mask=bm(s,o,width);rd=mask if load else 0;wr=mask if store else 0
  else:
   rd=sum(bm(s) for s in refs);wr=0
   unknown.append(dict(block=n,index=j,instruction=code.strip(),objects=sorted(refs)))
  seq.append((j,rd,wr));point_locations[n,j]=location(line,last);read|=rd & ~written;written|=wr
  for s in refs:accesses[s].append(dict(block=n,index=j,operation='read' if load else 'write' if store else 'address',instruction=code.strip(),**location(line,last)))
 effects[n]=seq;uses[n]=read;kills[n]=written
 for target in block['successors']:parents[target].add(n)
before=dict.fromkeys(blocks,0);after=dict(before);queue=deque(blocks);queued=set(queue)
while queue:
 n=queue.popleft();queued.remove(n);live=0
 for target in blocks[n]['successors']:live|=before[target]
 after[n]=live;incoming=uses[n]|(live & ~kills[n])
 if incoming!=before[n]:
  before[n]=incoming
  for parent in parents[n]-queued:queue.append(parent);queued.add(parent)
pinned=set(s for u in unknown for s in u['objects']);pinmask=sum(bm(s) for s in pinned)
points=[];deep=[];peak=None;lifetimes={s:[] for s in slots}
for n,seq in effects.items():
 live=after[n]
 for j,rd,wr in reversed(seq):
  during=live|wr|rd|pinmask
  live_before=rd | (live & ~wr) | pinmask
  live_after=live | pinmask
  measured=max((live_before,live_after),key=int.bit_count)
  point=dict(block=n,index=j,instruction=blocks[n]['lines'][j].strip(),bytes=measured.bit_count(),live_before_bytes=live_before.bit_count(),live_after_bytes=live_after.bit_count(),required_bytes_with_current_stores=during.bit_count(),direct_live_bytes=(measured & ~pinmask).bit_count(),pinned_bytes=pinmask.bit_count(),live_objects=describe(measured),**point_locations[n,j])
  if peak is None or point['bytes']>peak['bytes']:peak=point
  if any(wr & bm(s) or rd & bm(s) for s in slots if slots[s]['offset']==-576):deep.append(point)
  live=rd | (live & ~wr)
 for s in slots:
  if (before[n]|after[n]) & bm(s):lifetimes[s].append(n)
summary=dict(request='post-x5cCW4',mir_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),frame=int(re.search(r'^  stackSize: +(\d+)',fhead,re.M)[1]),object_count=len(slots),allocated_bytes=sum(v['size'] for v in slots.values()),unknown_accesses=unknown,pinned_objects=sorted(pinned),peak=peak,deepest_frame_points=sorted(deep,key=lambda x:-x['bytes'])[:6],overflow_objects=[dict(object=s,**info,access_count=len(accesses[s]),reads=sum(a['operation']=='read' for a in accesses[s]),writes=sum(a['operation']=='write' for a in accesses[s]),accesses=accesses[s],live_boundary_blocks=lifetimes[s]) for s,info in slots.items() if info['offset'] < -512])
for key in ['peak','deepest_frame_points']:
 for point in [summary[key]] if key=='peak' else summary[key]:
  point['resident_bytes']=sum(o['live_bytes'] for o in point['live_objects'] if o['kind']!='spill-slot')
  point['spill_bytes']=point['bytes']-point['resident_bytes']
(TASK/'live-frame.json').write_text(json.dumps(summary,indent=2)+'\n')
with gzip.open(TASK/'frame-accesses.json.gz','wt') as f:json.dump(dict(accesses=accesses,lifetimes=lifetimes),f)
with gzip.open(TASK/'packed.mir.gz','wb') as f:f.write(p.read_bytes())
print(json.dumps(dict(frame=summary['frame'],peak_bytes=peak['bytes'],resident=peak['resident_bytes'],spill=peak['spill_bytes'],unknown=len(unknown),deepest=[dict(bytes=x['bytes'],block=x['block'],index=x['index']) for x in summary['deepest_frame_points']])),flush=True)
