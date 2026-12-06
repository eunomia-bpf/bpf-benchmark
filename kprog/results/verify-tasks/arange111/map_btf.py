import json,struct,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
p=Path(sys.argv[1]);target=int(sys.argv[2]);e=ELFFile(p.open('rb'));btf=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data()
h=struct.unpack_from('<HBBIIIII',btf);strings=btf[h[3]+h[6]:h[3]+h[6]+h[7]]
def s(o):return strings[o:strings.index(b'\0',o)].decode(errors='replace')
hx=struct.unpack_from('<HBBIIIII',ext);pos=hx[3]+hx[6];end=pos+hx[7];size=struct.unpack_from('<I',ext,pos)[0];pos+=4;rows=[]
while pos<end:
 sec,n=struct.unpack_from('<II',ext,pos);pos+=8
 for _ in range(n):
  off,file,line,num=struct.unpack_from('<IIII',ext,pos);pos+=size
  if s(sec)=='kprobe/trusted':rows.append(dict(B=off//8,file=s(file),line=s(line),line_number=num>>10,column=num&1023))
idx=max(i for i,r in enumerate(rows) if r['B']<=target)
out=dict(object=str(p),target=target,rows=rows[max(0,idx-14):idx+5]);print(json.dumps(out,indent=2))
