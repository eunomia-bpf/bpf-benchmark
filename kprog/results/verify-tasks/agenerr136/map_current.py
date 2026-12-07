from pathlib import Path
import bisect,gzip,json,re,struct,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/agenerr136');rec=next(iter(json.loads((R/'records.json').read_text()).values()))
source=Path('/var/tmp/kprog-tmp/agenerr136/reconstructed.bpf.c').read_text().splitlines()
with open(rec['B'],'rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();head=struct.unpack_from('<HBBIIIIIII',x);p=head[3]+head[6];end=p+head[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={};matched=0
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;r=dict(B=off//8,file=st(file),text=st(line),line=col>>10)
   if r['file'].endswith('.c') and r['line']:
    assert source[r['line']-1].lstrip()==r['text'].lstrip(),(r['line'],r['text'])
    matched+=1
    prev=source[:r['line']];r['P']=next((m.group(1) for row in reversed(prev) if (m:=re.search(r'/\* (0x[0-9a-f]+):',row))),None)
   rows.append(r)
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');ordered=[main]+(['.text'] if '.text' in sections else []);mapping={};base=0
 for sec in ordered:
  rows=sections[sec];starts=[r['B'] for r in rows];slots=e.get_section_by_name(sec).data_size//8
  for n in range(slots):
   at=bisect.bisect_right(starts,n)-1
   mapping[str(base+n)]=dict(rows[at],B=base+n,section=sec) if at>=0 else dict(B=base+n,file='unmapped',line=0,text='',section=sec)
  base+=slots
info=dict(B=rec['B'],source_commit=rec['source_commit'],B_sha256=rec['B_sha256'],matching_generated_source_records=matched,mapping=mapping)
with gzip.open(R/'B-mapping.json.gz','wt') as f:json.dump(info,f)
print('mapped slots',len(mapping),'matching generated records',matched)
