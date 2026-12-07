import sys,re,json
from pathlib import Path
from collections import deque
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist8/kprog')
from verifier_shaping import machine_blocks
s=Path('/var/tmp/kprog-tmp/vfhist8/baseline.mir').read_text()
d=next(d for d in s.split('\n---\n') if 'body:             |' in d);head,body=d.split('body:             |',1)
slots={int(m[1]):dict(kind=m[2],size=int(m[3])) for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*type: ([\w-]+), offset: 0, size: (\d+),',head,re.M)}
shift=0; masks={}
for slot,o in slots.items():o['shift']=shift;masks[slot]=((1<<o['size'])-1)<<shift;shift+=o['size']
blocks=machine_blocks(body);parents={n:set() for n in blocks};effects={};uses={};kills={};pinned=0
pat=re.compile(r'\b(LDD|LDW32|LDH32|LDB32|STD|STW32|STH32|STB32|STD_imm|STW_imm|STH_imm|STB_imm) (?:.*?, )?%stack\.(\d+), (\d+)')
widths=dict(LDD=8,LDW32=4,LDH32=2,LDB32=1,STD=8,STW32=4,STH32=2,STB32=1,STD_imm=8,STW_imm=4,STH_imm=2,STB_imm=1)
for n,b in blocks.items():
 seq=[];read=written=0
 for i,l in enumerate(b['lines']):
  code=l.split(' :: ',1)[0];refs=set(map(int,re.findall(r'%stack\.(\d+)',code)))
  if not refs:continue
  m=pat.search(code)
  if m:
   op,sl,off=m.groups();sl=int(sl);off=int(off);st=op.startswith('ST');mask=((1<<widths[op])-1)<<(slots[sl]['shift']+off);rd=0 if st else mask;wr=mask if st else 0
  else:
   mask=sum(masks[sl] for sl in refs);pinned|=mask;rd=mask;wr=0
  seq.append((i,rd,wr));read|=rd&~written;written|=wr
 effects[n]=seq;uses[n]=read;kills[n]=written
 for t in b['successors']:parents[t].add(n)
before=dict.fromkeys(blocks,0);after=dict(before);q=deque(blocks);queued=set(q)
while q:
 n=q.popleft();queued.remove(n);live=0
 for t in blocks[n]['successors']:live|=before[t]
 after[n]=live;incoming=uses[n]|(live&~kills[n])
 if incoming!=before[n]:
  before[n]=incoming
  for p in parents[n]-queued:q.append(p);queued.add(p)
def describe(n,i,mask):
 resident=sum((mask&masks[s]).bit_count() for s in slots if slots[s]['kind']!='spill-slot')
 return dict(block=n,index=i,instruction=blocks[n]['lines'][i].strip(),bytes=mask.bit_count(),resident_bytes=resident,spill_bytes=mask.bit_count()-resident)
peak=None;occupancy=None;deep=[]
for n,seq in effects.items():
 live=after[n]
 for i,rd,wr in reversed(seq):
  after_live=live|pinned;occ=live|rd|wr|pinned;live=rd|(live&~wr);point=max(live|pinned,after_live,key=int.bit_count)
  if peak is None or point.bit_count()>peak['bytes']:peak=describe(n,i,point)
  if occupancy is None or occ.bit_count()>occupancy['bytes']:occupancy=describe(n,i,occ)
  if re.search(r'%stack\.562(?!\d)',blocks[n]['lines'][i]):deep.append(describe(n,i,point))
r=dict(peak=peak,write_occupancy=occupancy,deepest=max(deep,key=lambda x:x['bytes']),pinned_bytes=pinned.bit_count())
Path('/workspaces/kprog-raw/vfhist8/measurement.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
