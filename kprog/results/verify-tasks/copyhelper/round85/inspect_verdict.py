from pathlib import Path
from elftools.elf.elffile import ELFFile
import json,struct,bisect,gzip,re,hashlib
raw=Path('/workspaces/kprog-raw/copyhelper84');out=Path('/workspaces/kprog-raw/copyhelper85')
obj=next((raw/'gen-x86').glob('*post-fg2gAp/trusted_x86.bpf.o'))
source=Path('/var/tmp/kprog-tmp/copyhelper84/source.c').read_text().splitlines()
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows
 rows=sections['kprobe/trusted'];keys=[v['B'] for v in rows];code=e.get_section_by_name('kprobe/trusted').data()
 evidence=[]
 for n in [128612,128613,128614]:
  r=dict(rows[bisect.bisect_right(keys,n)-1]);r['debug_B']=r.pop('B');r['B']=n;r['instruction']=code[n*8:n*8+8].hex()
  r['source_text_matches']=0<r['line']<=len(source) and source[r['line']-1]==r['text']
  if r['source_text_matches']:
   for l in reversed(source[:r['line']]):
    m=re.search(r'/\* (0x[0-9a-f]+):',l)
    if m:r['preceding_P']=m[1];break
  evidence.append(r)
log=next((raw/'loads-post-fg2gAp').glob('*.log.gz'));t=gzip.open(log,'rt',errors='replace').read()
result=dict(source_commit='8dd8b1637b59f1f8715ae7033d623d9f859ce1a4',object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),log=str(log),verdict='refused',processed=int(re.search(r'processed (\d+) insns',t)[1]),first_refusal_B=128614,message='invalid write to stack R10 off=-528 size=8',frame_bytes=528,retained_frame_bytes=504,instructions=evidence)
(out/'instruction-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
for r in evidence:print(json.dumps(r))
