from pathlib import Path
import struct,subprocess,re,json
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr96'); obj=Path('/workspaces/kprog-raw/agenerr92/candidate/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz/trusted_arm64.bpf.o')
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
s=subprocess.check_output(['llvm-dwarfdump-18','--debug-info',str(obj)],text=True,stdin=subprocess.DEVNULL);labels=[]
for m in re.finditer(r'DW_TAG_label\n(.*?)(?=\n\s*\n|\Z)',s,re.S):
 t=m[1];name=re.search(r'DW_AT_name\s+\("arm64_l_([0-9a-f]+)"\)',t);line=re.search(r'DW_AT_decl_line\s+\((\d+)\)',t);addr=re.search(r'DW_AT_low_pc\s+\((0x[0-9a-f]+)\)',t)
 if name and line and addr:labels.append(dict(P='0x'+name[1],line=int(line[1]),B=int(addr[1],16)//8))
s=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(obj.with_name('trusted_arm64.proof.o'))],text=True,stdin=subprocess.DEVNULL);native={}
for line in s.splitlines():
 m=re.match(r'\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(.*)',line)
 if m:native[hex(int(m[1],16))]=m[3].strip()
(R/'mapping-index.json').write_text(json.dumps(dict(main=main,helper_base=base,sections=sections,labels=labels,native=native)))
print('Mapping index:',len(labels),'native labels;',base,'main instructions;',len(native),'native instructions')
