from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,collections
P=Path('/workspaces/kprog-raw/xframe109/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
with P.open('rb') as f: code=ELFFile(f).get_section_by_name('kprobe/trusted').data()
ins=[struct.unpack_from('<BBhi',code,n) for n in range(0,len(code),8)]
def effects(n):
 op,rs,off,imm=ins[n];cl=op&7;dst=rs&15;src=rs>>4;reads=set();writes=set();nexts=[n+1]
 if cl==0: writes={dst};nexts=[n+2] if op==0x18 else [n+1]
 elif cl==1: reads={src};writes={dst}
 elif cl==2: reads={dst}
 elif cl==3: reads={dst,src}
 elif cl in (4,7):
  writes={dst};reads=({dst} if op&0xf0!=0xb0 else set())|({src} if op&8 else set())
 elif cl in (5,6):
  kind=op&0xf0
  if kind==0x80:
   reads={1,2} if (src==0 and imm==1) or src==1 else {1,2,3,4,5};writes={0,1,2,3,4,5}
  elif kind==0x90: reads={0};nexts=[]
  elif kind==0: nexts=[n+1+(imm if op==0x06 else off)]
  else: reads={dst}|({src} if op&8 else set());nexts=[n+1,n+1+(imm if op==0x06 else off)]
 return reads,writes,nexts
out=[]
# The retained B has one .text function, release_stack_bytes(start,end);
# its two scalar parameters read R1/R2, and no R3 input.

for start,reg in [(b,r) for b in (152580,152583,152608) for r in (0,1,3,4,5,6,7,8,9)]:
 q=collections.deque([start]);seen=set();uses=set();defs=set()
 while q:
  n=q.popleft()
  if n in seen or not 0<=n<len(ins):continue
  seen.add(n);reads,writes,nexts=effects(n)
  if reg in reads:uses.add(n);continue
  if reg in writes:defs.add(n);continue
  q.extend(nexts)
 out.append(dict(start_B=start,register=f'R{reg}',visited=len(seen),first_reads=sorted(uses),first_writes=sorted(defs)))
Path('/workspaces/kprog-raw/xframe112/register-liveness-long-jumps.json').write_text(json.dumps(out,indent=2)+'\n')
for r in out:
 if r['start_B']==152580:print(r)
