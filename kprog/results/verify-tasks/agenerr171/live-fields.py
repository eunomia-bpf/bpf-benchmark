from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,collections
r=Path('/workspaces/kprog-raw/agenerr171');p=Path('/workspaces/kprog-raw/agenerr169/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.bpf.o')
with p.open('rb') as f:data=ELFFile(f).get_section_by_name('kprobe/trusted').data()
ops=[struct.unpack_from('<BBhi',data,i) for i in range(0,len(data),8)]
use=[];define=[];successors=[];pred=[[] for _ in ops]
reg=lambda n:1<<n
for i,(op,rs,off,imm) in enumerate(ops):
 cls=op&7;dst=rs&15;src=rs>>4;u=d=0;succ=[i+1] if i+1<len(ops) else []
 if op==0x18:d=reg(dst);succ=[i+2] if i+2<len(ops) else []
 elif op==0:succ=[]
 elif cls==1:
  u=reg(src);d=reg(dst)
  if src==10:
   size={0:4,8:2,16:1,24:8}.get(op&24,8)
   for n in range(off,off+size):
    if -512<=n<0:u|=1<<(11+512+n)
 elif cls in (2,3):
  u=reg(dst)|(reg(src) if cls==3 else 0)
  if dst==10:
   size={0:4,8:2,16:1,24:8}.get(op&24,8)
   for n in range(off,off+size):
    if -512<=n<0:d|=1<<(11+512+n)
 elif cls in (4,7):
  d=reg(dst);u=(0 if op&0xf0==0xb0 else reg(dst))|(reg(src) if op&8 else 0)
 elif cls in (5,6):
  j=op&0xf0
  if j==0x80:u=sum(reg(n) for n in range(1,6));d=sum(reg(n) for n in range(6))
  elif j==0x90:u=reg(0);succ=[]
  elif j==0:succ=[i+1+off]
  else:u=reg(dst)|(reg(src) if op&8 else 0);succ+=[i+1+off]
 use.append(u);define.append(d);successors.append([n for n in succ if 0<=n<len(ops)])
 for n in successors[-1]:pred[n].append(i)
live=[0]*len(ops);q=collections.deque(range(len(ops)-1,-1,-1));queued=set(q)
while q:
 i=q.popleft();queued.discard(i);v=use[i]
 for n in successors[i]:v|=live[n]&~define[i]
 if live[i]!=v:
  live[i]=v
  for n in pred[i]:
   if n not in queued:q.append(n);queued.add(n)
e=json.loads((r/'loop-head-evidence.json').read_text())
for h in e['heads']:
 mask=live[h['B']+1];names=[]
 for name in h['differing']:
  if name.startswith('R'):bits=reg(int(name[1:].split('_')[0]))
  else:
   off=-int(name.split('-')[1].split('_')[0]);bits=sum(1<<(11+512+n) for n in range(off,min(off+8,0)))
  if mask&bits:names.append(name)
 h['varying_live_direct_fields']=names
 h['liveness_method']='Backward bytecode register and direct-fp-slot liveness at iterator return; helper arguments conservatively R1..R5. Indirect memory aliases are not resolved.'
 print(h['B'],h['native_loop_head'],','.join(names))
(r/'loop-head-evidence.json').write_text(json.dumps(e,indent=2)+'\n')
