import json,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
root=Path('/workspaces/kprog-raw/atetframe92')
obj=root/'gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o'
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def name(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
 ext=e.get_section_by_name('.BTF.ext').data();hdr=struct.unpack_from('<HBBIIIIIII',ext);start=hdr[3]+hdr[6];end=start+hdr[7];size=struct.unpack_from('<I',ext,start)[0];i=start+4;rows=[]
 while i<end:
  sec,n=struct.unpack_from('<II',ext,i);i+=8
  for _ in range(n):
   off,fn,line,lc=struct.unpack_from('<IIII',ext,i);i+=size
   if name(sec)=='kprobe/trusted':rows.append(dict(B=off//8,byte_offset=off,file=name(fn),line=lc>>10,column=lc&1023,text=name(line)))
 before=[r for r in rows if r['B']<=179560];hit=before[-1];near=sorted([r for r in rows if abs(r['B']-179560)<=100],key=lambda r:r['B'])
 result=dict(object=str(obj),B=179560,byte_offset=179560*8,location=hit,nearby=near)
 Path('/workspaces/kprog-raw/atetframe93/instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
 print('B179560 source line',hit['line'],'text',hit['text'])
 for r in near[:20]:print(r['B'],r['line'],r['text'][:200])
