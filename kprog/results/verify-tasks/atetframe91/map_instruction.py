from pathlib import Path
import json,struct,gzip,re
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe91');P=Path('/workspaces/kprog-raw/atetframe86/recovery88/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o');target=245470
with P.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def s(off):return strings[off:strings.find(b'\0',off)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);start=h[3]+h[6];end=start+h[7];size=struct.unpack_from('<I',x,start)[0];pos=start+4;rows=[]
 while pos<end:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for i in range(n):
   offset,file,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if s(sec)=='kprobe/trusted':rows.append(dict(B=offset//8,file=s(file),source=s(line),line=lc>>10,column=lc&1023))
 prev=[r for r in rows if r['B']<=target][-1];near=[r for r in rows if target-15<=r['B']<=target+15]
 sec=e.get_section_by_name('kprobe/trusted');ins=[]
 for i in range(target-3,target+4):
  op,reg,off,imm=struct.unpack_from('<BBhi',sec.data(),i*8);ins.append(dict(B=i,opcode=op,dst=reg&15,src=reg>>4,offset=off,immediate=imm))
 result=dict(B=target,source=prev,near=near,instructions=ins)
(R/'instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(B=target,source=prev,instructions=ins),indent=2))
