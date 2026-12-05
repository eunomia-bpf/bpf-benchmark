from pathlib import Path
import json,gzip,struct,bisect,re,collections
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit20');key='x86_kvm_corpus_20261201_164031_677736-post-13aOPX';O=Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe13')
with (R/'gen'/key/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 source=(R/'trusted_x86.bpf.c').read_text().splitlines()
 def mapb(n):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];pos=bisect.bisect_right([v['B'] for v in rows],idx)-1;r=dict(rows[pos]);r.update(B=n)
  context=next((v for v in reversed(rows[:pos+1]) if v['file'].endswith('.c')),None)
  if context and not r['file'].endswith('.c'):
   r['generated_context_line']=context['line'];r['generated_context_text']=context['text']
   at=min(context['line'],len(source));r['P']=next((v.strip() for v in reversed(source[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
  if r['file'].endswith('.c'):
   at=min(r['line'],len(source));r['P']=next((v.strip() for v in reversed(source[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
  return r
