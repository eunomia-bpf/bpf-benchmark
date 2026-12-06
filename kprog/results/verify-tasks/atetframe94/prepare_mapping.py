from pathlib import Path
import collections,re,gzip,tarfile,json,struct,bisect,subprocess,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/atetframe94');B=Path('/workspaces/kprog-raw/atetframe86/recovery88/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o')
with B.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def s(off):return strings[off:strings.find(b'\0',off)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);start=h[3]+h[6];end=start+h[7];size=struct.unpack_from('<I',x,start)[0];pos=start+4;rows=[]
 while pos<end:
  sec,n=struct.unpack_from('<II',x,pos);pos+=8
  for i in range(n):
   offset,file,line,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if s(sec)=='kprobe/trusted':rows.append(dict(B=offset//8,file=s(file),source=s(line),line=lc>>10,column=lc&1023))
rows.sort(key=lambda x:x['B']);indices=[r['B'] for r in rows]
source=Path('/var/tmp/kprog-tmp/atetframe94/post-JJoagQ.c').read_text().splitlines();native=[];last=None
for i,l in enumerate(source,1):
 m=re.search(r'/\* 0x([0-9a-f]+): (.*?) \*/',l)
 if m:last={'P':int(m[1],16),'native_instruction':m[2]}
 native.append(last)
line_map={}
for a in rows:
 line=a['line']
 if a['file'].endswith('trusted_arm64.bpf.c') and 0<line<=len(source):
  line_map[str(line)]={'source_reconstructed_matches':source[line-1].strip()==a['source'].strip(),**(native[line-1] or {})}
(R/'generated-line-map.json').write_text(json.dumps(line_map,indent=2)+'\n')
print('retained generated-line mappings',len(line_map))
