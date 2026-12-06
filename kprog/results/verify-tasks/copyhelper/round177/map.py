import struct,json
from pathlib import Path
from elftools.elf.elffile import ELFFile
obj=Path('/workspaces/kprog-raw/copyhelper176/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();hdr=struct.unpack_from('<HBBIIIIIII',x);at=hdr[3]+hdr[6];end=at+hdr[7];size=struct.unpack_from('<I',x,at)[0];at+=4;rows=[]
 while at<end:
  name,n=struct.unpack_from('<II',x,at);at+=8
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',x,at);at+=size
   if 12075<=off//8<=12100:rows.append(dict(section=st(name),B=off//8,file=st(file),line=st(line),source_line=lc>>10))
Path('/workspaces/kprog-raw/copyhelper177/btf-map.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps([dict(B=r['B'],line=r['line'],source_line=r['source_line']) for r in rows]))
