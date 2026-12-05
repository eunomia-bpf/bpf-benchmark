from pathlib import Path
import json,struct,bisect,re
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit13')
D=Path('/workspaces/kprog-raw/xtetlimit14')
key=(R/'requests.tsv').read_text().splitlines()[0].split('	');key=key[0]+'-'+key[2]
with (R/'gen'/key/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 source=(R/'trusted_x86.bpf.c').read_text().splitlines()
 def mapb(n):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];r=dict(rows[bisect.bisect_right([v['B'] for v in rows],idx)-1]);r.update(B=n)
  if r['file'].endswith('.c'):
   at=min(r['line'],len(source));r['P']=next((v.strip() for v in reversed(source[max(0,at-150):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
  return r
 nums=[63798]
 hp=D/'diagnostic/histogram.json'
 if hp.exists():nums+= [v['B'] for v in json.loads(hp.read_text())['top']]
 mappings=[mapb(n) for n in nums]
 (D/'source-mapping.json').write_text(json.dumps(mappings,indent=2)+chr(10))
 for m in mappings[:5]:print(json.dumps(m))
