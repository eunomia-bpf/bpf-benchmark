import gzip,re,json,struct,collections
from pathlib import Path
from elftools.elf.elffile import ELFFile
raw=Path('/workspaces/kprog-raw/copyhelper224')
old=Path('/workspaces/kprog-raw/copyhelper223')
log=old/'loads/loads-post-fg2gAp/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp.log.gz'
counts=collections.Counter();tail=collections.deque(maxlen=12)
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  m=re.match(r'(\d+): \([0-9a-f]{2}\)',line)
  if m: counts[int(m[1])]+=1
  tail.append(line.rstrip())
(raw/'predecessor-log-evidence.json').write_text(json.dumps(dict(most_visited=counts.most_common(25),tail=list(tail)),indent=2)+'\n')
p=old/'gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o'
with p.open('rb') as f:
 elf=ELFFile(f); b=elf.get_section_by_name('.BTF').data();e=elf.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 eh=struct.unpack_from('<HBBIIIII',e);start=eh[3]+eh[6];end=start+eh[7];size=struct.unpack_from('<I',e,start)[0];at=start+4;records=[]
 while at<end:
  sec,n=struct.unpack_from('<II',e,at);at+=8
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',e,at);at+=size
   if string(sec)=='kprobe/trusted': records.append(dict(B=off//8,file=string(file),C_line=lc>>10,source_line=string(line)))
 queries=[103415]+[x[0] for x in counts.most_common(6)]
 out=[]
 for q in queries:
  before=max((i for i,r in enumerate(records) if r['B']<=q),default=0)
  for r in records[max(0,before-1):before+2]:out.append(dict(r,query_B=q))
(raw/'predecessor-btf-context.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(most_visited=counts.most_common(3),mapping=[dict(B=r['B'],source_line=r['source_line']) for r in out[:3]])))
