import struct,sys
from elftools.elf.elffile import ELFFile
p=sys.argv[1]; low=int(sys.argv[2]); high=int(sys.argv[3])
e=ELFFile(open(p,'rb')); b=e.get_section_by_name('.BTF').data(); h=struct.unpack_from('<HBBIIIII',b); s=b[h[3]+h[6]:h[3]+h[6]+h[7]]
def string(o):return s[o:s.index(b'\0',o)].decode(errors='replace')
x=e.get_section_by_name('.BTF.ext').data(); magic,vers,flags,hl,fo,fl,lo,ll=struct.unpack_from('<HBBIIIII',x); off=hl+lo; end=off+ll; sz=struct.unpack_from('<I',x,off)[0]; off+=4
while off<end:
 sec,n=struct.unpack_from('<II',x,off);off+=8
 for _ in range(n):
  addr,file,line,col=struct.unpack_from('<IIII',x,off);off+=sz
  if low<=addr//8<=high: print(addr//8,col>>10,string(line))
