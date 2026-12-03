import struct,gzip,re
from pathlib import Path
from elftools.elf.elffile import ELFFile
r=Path('/workspaces/kprog-raw/xrange12/candidate-fixed');obj=next((r/'gen').glob('*ByqAD8/trusted_x86.bpf.o'));log=next((r/'verdicts').glob('*ByqAD8.log.gz'))
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBB5I',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(o):return ss[o:].split(b'\0',1)[0].decode()
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBB7I',x);d=x[h[3]+h[6]:h[3]+h[6]+h[7]];z=struct.unpack_from('<I',d)[0];pos=4;rows=[]
 while pos<len(d):
  n,c=struct.unpack_from('<II',d,pos);pos+=8
  for _ in range(c):
   off,fi,line,col=struct.unpack_from('<IIII',d,pos);pos+=z;t=st(line)
   if 'X86_OP_ALU_REG, X86_RCX, X86_RCX, X86_WIDTH_32' in t or ('X86_OP_MOV_LOAD, X86_RSI, X86_RDX' in t and 'X86_RCX' in t):rows.append((off//8,t))
print('copy instructions',rows)
indexes={i for i,t in rows};seen={};last=''
with gzip.open(log,'rt') as f:
 for line in f:
  m=re.match(r'(\d+): ',line)
  if m and int(m[1]) in indexes:seen.setdefault(int(m[1]),line.strip())
print('observed copy states',len(seen))
for k,v in seen.items():print(v[:1200])
