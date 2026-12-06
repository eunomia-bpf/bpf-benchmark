from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json
R=Path('/workspaces/kprog-raw/arange103')
B=Path('/workspaces/kprog-raw/arange101/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b)
 strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def name(o): return strings[o:strings.index(b'\0',o)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();v=struct.unpack_from('<HBBIIIIIII',x);pos=v[3]+v[6];end=pos+v[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;sections={}
 while pos<end:
  no,n=struct.unpack_from('<II',x,pos);pos+=8;rows=[]
  for _ in range(n):
   off,fil,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   rows.append(dict(B=off//8,file=name(fil),line=lc>>10,source=name(line)))
  sections[name(no)]=rows
 main=next(s.name for s in e.iter_sections() if s['sh_flags']&4 and s.name!='.text' and s['sh_size'])
 report=dict(object=str(B),main=main,main_instructions=e.get_section_by_name(main)['sh_size']//8,sections=sections)
(R/'btf-map.json').write_text(json.dumps(report,indent=2)+'\n')
print('Mapped',sum(map(len,sections.values())),'source records;',report['main_instructions'],'main instructions')
