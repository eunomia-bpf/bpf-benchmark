from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,gzip,re,json,bisect
R=Path('/workspaces/kprog-raw/xtetlimit131'); R.mkdir(exist_ok=True); P=Path('/workspaces/kprog-raw/xtetlimit130/candidate-gen/x86_kvm_corpus_20261201_164031_677736-post-13aOPX/trusted_x86.bpf.o')
with P.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data(); ext=e.get_section_by_name('.BTF.ext').data();code=e.get_section_by_name('kprobe/trusted').data(); base=len(code)//8
h=struct.unpack_from('<I',b,4)[0]; so,sl=struct.unpack_from('<II',b,16); strings=b[h+so:h+so+sl]
def string(off):return strings[off:strings.index(b'\0',off)].decode(errors='replace')
h=struct.unpack_from('<I',ext,4)[0];lo,ll=struct.unpack_from('<II',ext,16);buf=ext[h+lo:h+lo+ll];size=struct.unpack_from('<I',buf)[0];pos=4;records=[]
while pos<len(buf):
 sec,count=struct.unpack_from('<II',buf,pos);pos+=8
 for i in range(count):
  off,file,line,lc=struct.unpack_from('<IIII',buf,pos);pos+=size
  if string(sec) in ('kprobe/trusted','.text'):records.append(dict(B=off//8+(base if string(sec)=='.text' else 0),section=string(sec),file=string(file),text=string(line),line=lc>>10))
records.sort(key=lambda x:x['B']); keys=[r['B'] for r in records]
(R/'btf-source-records.json').write_text(json.dumps(records))
print('records',len(records))
