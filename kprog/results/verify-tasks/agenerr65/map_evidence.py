from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,bisect,json,re,gzip,hashlib,collections
R=Path('/workspaces/kprog-raw/agenerr65');old=Path('/workspaces/kprog-raw/agenerr63');rec=next(iter(json.loads((old/'records.json').read_text()).values()));src=Path('/var/tmp/kprog-tmp/agenerr63/post-xKDiTz.c').read_text().splitlines()
with open(rec['B'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode()
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10,col=col&1023))
  sections[st(name)]=rows
 rows=sections['kprobe/trusted'];offsets=[v['B'] for v in rows]
 def mapped(n):
  r=dict(rows[bisect.bisect_right(offsets,n)-1]);r.update(B=n,section='kprobe/trusted');at=r['line'];r['source_line_matches']=r['text'].strip()==src[at-1].strip() if at else False
  prior=src[max(0,at-150):at];r['P']=next((v.strip() for v in reversed(prior) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
  r['native_label']=next((v.strip().split(':',1)[0] for v in reversed(prior) if re.match(r'arm64_l_[0-9a-f]+:',v)),None)
  return r
 targets=list(range(29811,29819))+list(range(21255,21268))+[v['B'] for v in json.loads((R/'histogram.json').read_text())['top'][:12]]
 cap=[r['B'] for r in rows if r['line']==48887];targets+=cap
 code=e.get_section_by_name('kprobe/trusted').data()
 writes=[]
 for n in range(len(code)//8):
  op,regs,off,imm=struct.unpack_from('<BBhi',code,n*8)
  if op&7 in (2,3) and regs&15==10 and off==-200:writes.append(n)
 targets+=writes
 out=[mapped(n) for n in dict.fromkeys(targets)]
 (R/'fp200-writes.json').write_text(json.dumps(writes))
 (R/'source-map.json').write_text(json.dumps(out,indent=2)+'\n')
