from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json
out={}
for task in ['xframe108','xframe109']:
 obj=Path('/workspaces/kprog-raw')/task/'gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.o'
 with obj.open('rb') as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
  def st(i):return ss[i:ss.index(b'\0',i)].decode(errors='replace')
  x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);a=h[3]+h[6];end=a+h[7];size=struct.unpack_from('<I',x,a)[0];a+=4;matched=[]
  while a<end:
   name,n=struct.unpack_from('<II',x,a);a+=8;rows=[]
   for _ in range(n):
    off,fi,li,co=struct.unpack_from('<IIII',x,a);a+=size;rows.append((off//8,st(li),co>>10))
   if st(name)!='kprobe/trusted':continue
   for i,(off,text,line) in enumerate(rows):
    if 'X86_OP_MOV_STORE_REG, X86_RSP, X86_R12, X86_WIDTH_32' in text and '4ULL' in text:
     matched.append(dict(start_B=off,stop_B=rows[i+1][0] if i+1<len(rows) else None,line=line,text=text))
  out[task]=matched
Path('/workspaces/kprog-raw/xframe110/store-regions.json').write_text(json.dumps(out,indent=2)+'\n')
for task,rows in out.items():
 print(task,'matching source regions',len(rows),'near diagnostic',[(r['start_B'],r['stop_B'],r['line']) for r in rows if 140000<r['start_B']<165000])
