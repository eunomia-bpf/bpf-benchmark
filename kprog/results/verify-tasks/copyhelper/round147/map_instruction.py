import struct,json,sys
from elftools.elf.elffile import ELFFile
with open(sys.argv[1], 'rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); x=e.get_section_by_name('.BTF.ext').data()
 h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def s(off):return strings[off:strings.index(b'\0',off)].decode()
 h=struct.unpack_from('<HBBIIIIIII',x);start=h[3]+h[6];end=start+h[7];size=struct.unpack_from('<I',x,start)[0];pos=start+4
 target=int(sys.argv[2])*8
 while pos<end:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8;rows=[]
  for i in range(n):
   off,file,line,num=struct.unpack_from('<IIII',x,pos);pos+=size
   if s(sec)=='kprobe/trusted' and off<=target:rows.append(dict(B=off//8,file=s(file),text=s(line),line=num>>10,column=num&1023))
  if rows: print(json.dumps(rows[-1],indent=2))
