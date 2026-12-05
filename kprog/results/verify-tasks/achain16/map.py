from pathlib import Path
import struct,json,re,collections,bisect,gzip
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/achain16');old=json.loads((R/'candidate-record.json').read_text());proof=Path(old['B'])
with proof.open('rb') as f:
 e=ELFFile(f);sec=e.get_section_by_name('kprobe/trusted');buf=sec.data();bs={i//8:struct.unpack_from('<BBhi',buf,i) for i in range(0,len(buf),8)}
 b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];sz=struct.unpack_from('<I',x,p)[0];p+=4;loc=[]
 while p<end:
  name,n=struct.unpack_from('<II',x,p);p+=8
  for _ in range(n):
   off,file,line,lc=struct.unpack_from('<IIII',x,p);p+=sz
   if st(name)=='kprobe/trusted':loc.append((off//8,lc>>10,st(line),st(file)))

hist=json.loads((R/'histogram.json').read_text()) if (R/'histogram.json').exists() else {'top':[]};targets=list(dict.fromkeys([v['B'] for v in hist['top'][:12]]+[20046]));rows=[]
source=Path(json.loads((proof.parent/'artifacts.json').read_text())['simulator_source']);source=source if source.exists() else Path('/var/tmp/kprog-tmp/achain15/inspect/source.c');lines=source.read_text().splitlines();matches=sum(0<n<=len(lines) and lines[n-1].strip()==v.strip() for _,n,v,_ in loc);print('BTF/render line matches',matches,'of',len(loc))
for n in targets:
 at=bisect.bisect_right([v[0] for v in loc],n)-1;actual=loc[at];hit=next(v for v in reversed(loc[:at+1]) if v[3].endswith('trusted_arm64.bpf.c'));line=hit[1]
 assert lines[line-1].strip()==hit[2].strip(),(n,line);context=lines[max(0,line-22):line+2];addresses=[]
 for k in range(max(0,line-80),min(len(lines),line+2)):
  m=re.search(r'/\* 0x([a-f0-9]+): (.*?) \*/',lines[k])
  if m:addresses.append(dict(line=k+1,P='0x'+m[1],instruction=m[2]))
 row=dict(B=n,actual_btf=dict(line=actual[1],text=actual[2],file=actual[3]),source_line=line,btf_text=hit[2],native_context=addresses[-6:],source_excerpt=context);rows.append(row)
 print('B'+str(n),'line',line,'native',[(a['P'],a['instruction']) for a in addresses[-3:]])
(R/'instruction-evidence.json').write_text(json.dumps(dict(B=old['B'],source_commit=old['source_commit'],instructions=rows),indent=2)+chr(10))