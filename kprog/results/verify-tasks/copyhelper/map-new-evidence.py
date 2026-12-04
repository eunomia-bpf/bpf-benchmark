from pathlib import Path
from collections import deque
from elftools.elf.elffile import ELFFile
import json,gzip,re,struct,bisect
R=Path('/workspaces/kprog-raw/copyhelper');out=R/'evidence';records=[]
for arch,vdir,gdir in [('arm64','verdicts','gen'),('x86','verdicts-x86','gen-x86')]:
 for log in sorted((R/vdir).glob('*.log.gz')):
  post='post-'+log.name.split('-post-')[-1].split('.log')[0]
  with gzip.open(log,'rt',errors='replace') as f:tail=''.join(deque(f,45))
  (out/(post+'-after.txt')).write_text(tail)
  js=json.loads(log.with_name(log.name.replace('.log.gz','.json')).read_text())
  if js['status']=='accepted':records.append(dict(arch=arch,post=post,status='accepted'));continue
  ids=re.findall(r'^(\d+): \(',tail,re.M);idx=int(ids[-1]) if ids else None
  obj=R/gdir/log.name.removesuffix('.log.gz')/('trusted_arm64.bpf.o' if arch=='arm64' else 'trusted_x86.bpf.o')
  with obj.open('rb') as stream:
   e=ELFFile(stream);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);ss=b[h[3]+h[6]:h[3]+h[6]+h[7]]
   def string(o):return ss[o:ss.index(b'\0',o)].decode(errors='replace')
   x=e.get_section_by_name('.BTF.ext').data();_,_,_,hl,fo,fl,lo,ll=struct.unpack_from('<HBBIIIII',x);off=hl+lo;end=off+ll;sz=struct.unpack_from('<I',x,off)[0];off+=4;rec=[]
   while off<end:
    sec,n=struct.unpack_from('<II',x,off);off+=8
    for _ in range(n):
     addr,file,line,col=struct.unpack_from('<IIII',x,off);off+=sz
     if string(sec)!='.text':rec.append((addr//8,string(file),col>>10,string(line)))
  rec.sort();at=bisect.bisect_right([z[0] for z in rec],idx or 0)-1;mapping=rec[max(0,at-3):at+4]
  (out/(post+'-after-source.txt')).write_text('\n'.join(map(str,mapping))+'\n')
  records.append(dict(arch=arch,post=post,status=js['status'],B=idx,mapping=mapping))
(R/'after-source.json').write_text(json.dumps(records,indent=2)+'\n');print('new verdict evidence',len(records))
