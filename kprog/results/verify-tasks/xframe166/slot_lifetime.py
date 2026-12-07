"""Record conservative first frame-slot uses from the retained branch."""
import collections,json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe166')
B=Path('/workspaces/kprog-raw/xframe163/rdi/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o')
with B.open('rb') as stream:
 code=list(struct.iter_unpack('<BBhi',ELFFile(stream).get_section_by_name('kprobe/trusted').data()))
def scan(start):
 q=collections.deque([start]);seen=set();uses=collections.defaultdict(list)
 while q:
  b=q.popleft()
  if b in seen or not 0<=b<len(code):continue
  seen.add(b);op,r,off,imm=code[b];width={0:4,8:2,16:1,24:8}.get(op&24,0)
  read=op&7==1 and r>>4==10
  write=op&7 in (2,3) and r&15==10
  if (read or write) and max(off,-360)<min(off+width,-352):
   uses['first_read' if read else 'first_write'].append(dict(B=b,width=width,offset=off));continue
  if op==0x85:
   uses['call_boundary'].append(dict(B=b,immediate=imm));continue
  if op==0x95:
   uses['return_boundary'].append(dict(B=b));continue
  following=[b+1]
  if op&7 in (5,6) and op&240 not in (128,144):
   following=[b+1+(imm if op==6 else off)]+([] if op&240==0 else following)
  q.extend(following)
 return dict(start=start,visited=len(seen),uses=dict(uses))
op,r,off,imm=code[331593]
result=dict(request='post-0s9h2j',generating_commit='ff1588f7e2',slot='fp-360',scope='Conservative CFG walk, stops at the next slot access, call or return; no native-value equality inferred.',paths=[scan(331594),scan(331594+off)])
(R/'slot-lifetime-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
for p in result['paths']:print('start',p['start'],'visited',p['visited'],'first-use counts',{k:len(v) for k,v in p['uses'].items()})
