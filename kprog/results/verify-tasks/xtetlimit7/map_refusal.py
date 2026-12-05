from pathlib import Path
from elftools.elf.elffile import ELFFile
import struct,json
r=Path('/workspaces/kprog-raw/xtetlimit7');B=next((r/'gen').glob('*/trusted_x86.bpf.o'))
with B.open('rb') as f:
 e=ELFFile(f);bt=e.get_section_by_name('.BTF').data();ex=e.get_section_by_name('.BTF.ext').data()
 hdrlen,to,tl,so,sl=struct.unpack_from('<IIIII',bt,4);strings=bt[hdrlen+so:hdrlen+so+sl]
 def st(n):return strings[n:strings.find(b'\0',n)].decode(errors='replace')
 h,fo,fl,lo,ll=struct.unpack_from('<IIIII',ex,4);pos=h+lo;size=struct.unpack_from('<I',ex,pos)[0];pos+=4
 records=[]
 while pos<h+lo+ll:
  sec,num=struct.unpack_from('<II',ex,pos);pos+=8;section=st(sec)
  for _ in range(num):
   off,fn,line,col=struct.unpack_from('<IIII',ex,pos);pos+=size
   if section=='kprobe/trusted':records.append(dict(B=off//8,file=st(fn),text=st(line),line=col>>10))
 target=64357;near=sorted([x for x in records if x['B']<=target],key=lambda x:x['B'])[-1]
 lines=(r/'trusted_x86.bpf.c').read_text().splitlines();n=near['line']
 near['P']=next((x.strip() for x in reversed(lines[:n]) if '/* 0x' in x),'unknown')
 near['refusing_B']=target;near['source_commit']='ee0dd7b5d62ca61b5a216728ebbd64ce9a15723e';near['processed']=16777217
 (r/'refusal-mapping.json').write_text(json.dumps(near,indent=2)+'\n');print(json.dumps(near))
