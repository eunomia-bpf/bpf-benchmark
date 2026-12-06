from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json,re
r=Path('/workspaces/kprog-raw/xtetlimit42');B=next(Path('/workspaces/kprog-raw/xtetlimit41/gen').glob('*/trusted_x86.bpf.o'))
with B.open('rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',bt);strings=bt[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(o):return strings[o:strings.index(b'\0',o)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();_,_,_,hl,fo,fl,lo,ll=struct.unpack_from('<HBBIIIII',x);p=hl+lo;sz=struct.unpack_from('<I',x,p)[0];p+=4;rows=[]
 while p<hl+lo+ll:
  sec,n=struct.unpack_from('<II',x,p);p+=8
  for i in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',x,p);p+=sz
   if st(sec)=='kprobe/trusted':rows.append(dict(B=off//8,line=lc>>10,text=st(line)))
 data=e.get_section_by_name('kprobe/trusted').data();accesses=[]
 for i in range(0,len(data),8):
  op,regs,off,imm=struct.unpack_from('<BBhi',data,i)
  if off==-520 and (op==0x63 and regs&15==10 or op==0x61 and regs>>4==10):
   loc=next((x for x in reversed(rows) if x['B']<=i//8),None);native=next((x for x in reversed(rows) if x['B']<=i//8 and re.search(r'0x[0-9a-f]+',x['text'])),None)
   accesses.append(dict(B=i//8,operation='store' if op==0x63 else 'load',register=regs>>4 if op==0x63 else regs&15,location=loc,native=native))
(r/'slot216-bytecode.json').write_text(json.dumps(dict(source='9001dc2739',accesses=accesses),indent=2))
print('\n'.join(str((x['B'],x['operation'],re.findall(r'0x[0-9a-f]+',x['native']['text']))) for x in accesses))
