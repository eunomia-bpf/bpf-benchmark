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
 report=[]
 for at in range(286840,286950):
  code,regs,off,imm=struct.unpack_from('<BBhi',data,at*8);i=bisect.bisect_right(offsets,at)-1
  report.append(dict(B=at,code=hex(code),dst=regs&15,src=regs>>4,offset=off,imm=imm,source=rows[i]))
 Path('/workspaces/kprog-raw/copyhelper197/instruction-detail.json').write_text(json.dumps(report,indent=2)+'\n')
 for r in report:
  if r['B'] in [286851,286852,286853,286854,286855,286878,286879,286880,286881,286882,286883,286884,286885,286886,286887,286888,286889,286890]:
   print(r['B'],r['code'],r['dst'],r['src'],r['offset'],r['imm'],r['source']['text'][:130])
 positions=[r for r in rows if '__x86_copy_position' in r['text']]
 Path('/workspaces/kprog-raw/copyhelper197/position-mapping.json').write_text(json.dumps(positions,indent=2)+'\n')
 print('position records',len(positions),'examples',[(r['B'],r['text'][:80]) for r in positions[:3]])
