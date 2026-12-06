from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,bisect
B=Path('/workspaces/kprog-raw/xlsframe101/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
 hdr=struct.unpack_from('<I',bt,4)[0];off,size=struct.unpack_from('<II',bt,16);strings=bt[hdr+off:hdr+off+size]
 def string(at):return strings[at:strings.index(b'\0',at)].decode(errors='replace')
 eh=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);data=ext[eh+lo:eh+lo+ll];rec=struct.unpack_from('<I',data)[0];pos=4;records={}
 while pos<len(data):
  sec,num=struct.unpack_from('<II',data,pos);pos+=8;name=string(sec);rows=[]
  for _ in range(num):
   at,fn,src,line=struct.unpack_from('<IIII',data,pos);pos+=rec;rows.append((at//8,line>>10,string(src)))
  records[name]=rows

