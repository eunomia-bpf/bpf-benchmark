from pathlib import Path
import struct,bisect,re,json,gzip,collections
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xframe206')
G=Path('/workspaces/kprog-raw/xframe205/gen/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j')
SOURCE=Path('/var/tmp/kprog-tmp/xframe206/mapping/trusted_x86.bpf.c')
source=SOURCE.read_text().splitlines() if SOURCE.exists() else []
stream=(G/'trusted_x86.bpf.o').open('rb');e=ELFFile(stream)
b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
while p<end:
 name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
 for _ in range(num):
  off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
 sections[st(name)]=records
main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8

def mapb(n):
 sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];r=dict(rows[max(0,bisect.bisect_right([v['B'] for v in rows],idx)-1)]);r.update(B=n,section=sec)
 if r['file'].endswith('.c') and source and r['line']:
  matches=[i+1 for i,v in enumerate(source) if v.strip()==r['text'].strip()];at=min(matches,key=lambda i:abs(i-r['line'])) if matches else min(r['line'],len(source));r['reconstructed_line']=at;r['P']=next((v.strip() for v in reversed(source[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
 if r.get('reconstructed_line'):
  labels=[re.fullmatch(r'x86_l_([0-9a-f]+):', v) for v in source[:r['reconstructed_line']]]
  label=next((m for m in reversed(labels) if m),None)
  if label:r.update(P='0x'+label[1],mapping='enclosing native instruction label in reconstructed C')
 if not r.get('P'):
  result=re.search(r'__x86_copy_test_[0-9a-f]+_([0-9a-f]+)_result',r['text'])
  if result:r.update(P='0x'+result[1],mapping='native TEST address embedded in generated result name')
 code=e.get_section_by_name(sec).data();op,regs,off,imm=struct.unpack_from('<BBhi',code,idx*8);r['instruction']=dict(opcode=hex(op),dst=regs&15,src=regs>>4,offset=off,immediate=imm)
 return r

