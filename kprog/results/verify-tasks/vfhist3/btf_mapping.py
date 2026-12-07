import sys,struct,bisect,re
from pathlib import Path
import io,subprocess
def open_object(path):
 if Path(path).exists():return open(path,'rb')
 return io.BytesIO(subprocess.run(['zstd','-dcq',path+'.zst'],stdin=subprocess.DEVNULL,check=True,capture_output=True).stdout)
from elftools.elf.elffile import ELFFile
def mapping(path,index):
 with open_object(str(path)) as f:
  e=ELFFile(f);b=e.get_section_by_name('.BTF').data();ext=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<I',b,4)[0];so,sl=struct.unpack_from('<II',b,16);strings=b[h+so:h+so+sl]
  def string(o):return strings[o:strings.index(b'\0',o)].decode(errors='replace')
  h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[];main=next(s for s in e.iter_sections() if int(s['sh_flags'])&4 and s.name!='.text' and s['sh_size']);base=main['sh_size']//8
  while pos<len(buf):
   sec,count=struct.unpack_from('<II',buf,pos);pos+=8
   for i in range(count):
    off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
    if string(sec) in [main.name,'.text']:records.append(dict(B=off//8+(base if string(sec)=='.text' else 0),section=string(sec),file=string(file),text=string(line),line=lc>>10))
  records.sort(key=lambda q:q['B']);pre=[q for q in records if q['B']<=index];near=pre[-1] if pre else {};native=[q for q in pre if re.search(r'\b(?:x86_pc_|L_)[0-9a-fA-F]+\b',q['text'])];generated=[q for q in pre if q['file'].endswith('/trusted_x86.bpf.c')]
  return dict(B=index,nearest=near,nearby=pre[-5:],generated_site=generated[-1] if generated else None,native_anchor=native[-1] if native else None)
if __name__=='__main__':
 import json
 print(json.dumps(mapping(sys.argv[1],int(sys.argv[2])),indent=2))
