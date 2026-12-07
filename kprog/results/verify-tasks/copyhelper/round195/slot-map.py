from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,bisect
B=Path('/workspaces/kprog-raw/copyhelper193/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return s[i:s.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows
 rows=sections['kprobe/trusted']; offsets=[r['B'] for r in rows]; data=e.get_section_by_name('kprobe/trusted').data(); refs=[]
 for n in range(0,len(data),8):
  code,regs,off,imm=struct.unpack_from('<BBhi',data,n)
  if code&7 not in [1,2,3] or off not in [-48,-296]:continue
  if (code&7 in [2,3] and regs&15!=10) or (code&7==1 and regs>>4!=10):continue
  at=n//8;i=bisect.bisect_right(offsets,at)-1;source=rows[i]
  refs.append(dict(B=at,slot=off,operation='load' if code&7==1 else 'store',source=source,regs=regs,imm=imm))
 Path('/workspaces/kprog-raw/copyhelper195/slot-refs.json').write_text(json.dumps(refs,indent=2)+'\n')
 seen=set()
 for v in refs:
  if v['operation']!='store':continue
  key=(v['slot'],v['source']['line'],v['source']['text'])
  if key in seen:continue
  seen.add(key)
  print(v['slot'],v['B'],v['source']['line'],v['source']['text'][:160])
