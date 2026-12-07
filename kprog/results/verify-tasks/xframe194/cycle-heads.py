import bisect,collections,gzip,json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe194');G=Path('/workspaces/kprog-raw/xframe193/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j')
with (G/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data();b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for _ in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec)=='kprobe/trusted':records.append(dict(B=off//8,text=string(line),line=lc>>10))
records.sort(key=lambda r:r['B']);keys=[r['B'] for r in records]
def source(i):
 k=bisect.bisect_right(keys,i)-1
 return records[k] if k>=0 else None

import collections,gzip,re
ops=[struct.unpack_from('<BBhi',code,i) for i in range(0,len(code),8)]
def succ(n):
 op,regs,off,imm=ops[n]
 if op in (0x95,):return []
 if op&7 in (5,6) and op not in (0x85,0x8d):
  return [n+1+off] if op==0x05 else [n+1,n+1+off]
 return [n+(2 if op==0x18 else 1)]
def reaches(a,z):
 todo=[a];seen=set()
 while todo:
  n=todo.pop()
  if n==z:return True
  if n in seen or n<0 or n>=len(ops):continue
  seen.add(n);todo.extend(succ(n))
 return False
counts=collections.Counter();sample=collections.defaultdict(list)
with gzip.open('/workspaces/kprog-raw/xframe193/verdicts/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j.log.gz','rt') as f:
 for line in f:
  m=re.match(r'^(\d+): \(([0-9a-f]{2})\)',line)
  if m:counts[int(m[1])]+=1
cycles=[]
for n,(op,regs,off,imm) in enumerate(ops):
 if op&7 in (5,6) and op not in (0x85,0x8d,0x95) and off<0:
  head=n+1+off
  if counts[head] and reaches(head,n):cycles.append({'B':head,'latch':n,'visits':counts[head],'source':source(head),'latch_source':source(n)})
cycles.sort(key=lambda x:x['visits'],reverse=True)
(R/'cycle-heads.json').write_text(json.dumps(cycles,indent=2)+'\n')
for c in cycles[:3]:print(json.dumps(c))
