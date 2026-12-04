from pathlib import Path
from collections import deque
from elftools.elf.elffile import ELFFile
import json,gzip,struct,bisect,re,sys
R=Path('/workspaces/kprog-raw/copyhelper');out=R/'evidence';out.mkdir(exist_ok=True)
rs=json.loads((R/'before.json').read_text());summary=[]
for r in rs:
 log=Path(r['vlog'])
 with gzip.open(log,'rt',errors='replace') as f:tail=''.join(deque(f,45))
 (out/(r['post']+'-before.txt')).write_text(tail)
 indices=re.findall(r'^(\d+): \(',tail,re.M);idx=int(indices[-1]) if indices else None
 obj=Path(r['retained_B']) if r['arch']=='arm64' else Path(r['loaded_gen_json']).parent/'trusted_x86.bpf.o'
 from io import BytesIO
 import subprocess
 stream=obj.open('rb') if obj.exists() else BytesIO(subprocess.check_output(['zstd','-dcq',str(obj)+'.zst'],stdin=subprocess.DEVNULL))
 e=ELFFile(stream);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def string(o):return ss[o:ss.index(b'\0',o)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();_,_,_,hl,fo,fl,lo,ll=struct.unpack_from('<HBBIIIII',x);off=hl+lo;end=off+ll;sz=struct.unpack_from('<I',x,off)[0];off+=4;rec=[]
 while off<end:
  sec,n=struct.unpack_from('<II',x,off);off+=8
  for _ in range(n):
   addr,file,line,col=struct.unpack_from('<IIII',x,off);off+=sz
   if string(sec)!='.text':rec.append((addr//8,string(file),col>>10,string(line)))
 rec.sort();at=bisect.bisect_right([z[0] for z in rec],idx or 0)-1;mapping=rec[max(0,at-3):at+4]
 (out/(r['post']+'-source.txt')).write_text('\n'.join(map(str,mapping))+'\n')
 summary.append(dict(post=r['post'],arch=r['arch'],B=idx,object=str(obj),mapping=mapping))
(R/'before-source.json').write_text(json.dumps(summary,indent=2)+'\n')
print('retained refusal windows and source records:',len(summary))
