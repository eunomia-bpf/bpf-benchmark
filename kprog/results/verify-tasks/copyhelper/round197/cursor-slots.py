from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,bisect
B=Path('/workspaces/kprog-raw/copyhelper196/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return s[i:s.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows

 rows=sections['kprobe/trusted']; offsets=[r['B'] for r in rows]; data=e.get_section_by_name('kprobe/trusted').data()

 out=[]
 for n,r in enumerate(rows):
  if not (286800 <= r['B'] <= 292000) or 'X86_R13' not in r['text']:continue
  end=rows[n+1]['B'] if n+1<len(rows) else r['B']+1
  accesses=[]
  for at in range(r['B'],end):
   op,regs,off,imm=struct.unpack_from('<BBhi',data,at*8)
   if (op & 7 in (2,3) and regs&15==10 or op & 7==1 and regs>>4==10) and off<0:accesses.append(dict(B=at,op=hex(op),offset=off))
  if accesses:out.append(dict(B=r['B'],source=r['text'],accesses=accesses))
 Path('/workspaces/kprog-raw/copyhelper197/cursor-slots.json').write_text(json.dumps(out,indent=2)+'\n')
 for r in out[:12]:print(r['B'],r['source'][:100],r['accesses'][:5])
