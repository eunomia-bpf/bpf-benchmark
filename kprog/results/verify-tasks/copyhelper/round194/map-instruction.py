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
 rows=sections['kprobe/trusted'];i=bisect.bisect_right([r['B'] for r in rows],286940)-1
 evidence={'B':286940,'btf':rows[i],'preceding_main_source':next((r for r in reversed(rows[:i+1]) if r['file'].endswith('trusted_x86.bpf.c')),None),'nearby':rows[max(0,i-2):i+3]}
 Path('/workspaces/kprog-raw/copyhelper194/btf-mapping.json').write_text(json.dumps(evidence,indent=2)+'\n')
 for r in evidence['nearby']:print(r['B'],r['line'],r['text'][:200])
 print('preceding_main_source',json.dumps(evidence['preceding_main_source']))
