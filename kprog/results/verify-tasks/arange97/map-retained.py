from pathlib import Path
import json,struct,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange97');P=Path('/workspaces/kprog-raw/arange95/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o')
with P.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(o):return s[o:s.index(b'\0',o)].decode()
 b=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',b);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',b,pos)[0];pos+=4;rows=[]
 while pos<end:
  sec,n=struct.unpack_from('<II',b,pos);pos+=8
  for _ in range(n):
   pc,fn,txt,loc=struct.unpack_from('<IIII',b,pos);pos+=size
   if st(sec)=='kprobe/trusted' and 151000<=pc//8<=152850:rows.append(dict(B=pc//8,line=loc>>10,source=st(txt)))
 code=e.get_section_by_name('kprobe/trusted').data()
 insns=[dict(B=i,code=c,dst=r&15,src=r>>4,offset=o,immediate=k) for i in range(151000,152850) for c,r,o,k in [struct.unpack_from('<BBhi',code,i*8)]]
(R/'retained-mapping.json').write_text(json.dumps(dict(source_commit='44acc5696bd21b681327a10145b2588813623409',object=str(P),sha256=hashlib.sha256(P.read_bytes()).hexdigest(),lines=rows,instructions=insns),indent=2)+'\n')
a=[r for r in rows if any(s in r['source'] for s in ['__a64_left','__a64_right','__a64_minimum','__a64_incremented','count_compare','COPY_COUNT','COPY_MIN'])]
print('mapped',len(rows),'source records,',len(insns),'instructions; count records',len(a))
for row in a[:16]:print(row)
