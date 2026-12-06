from pathlib import Path
import json,struct,bisect,re,collections,hashlib
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/arange144');D=next(p for p in Path('/var/tmp/kprog-tmp/arange144/retained').iterdir() if p.name.endswith('post-fSeJSO'));src=Path('/var/tmp/kprog-tmp/arange144/post-fSeJSO.c').read_text().splitlines()
with (D/'trusted_arm64.bpf.o').open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,text=st(line),line=col>>10))
  sections[st(name)]=rows
 main=next(n for n in sections if n!='.text');base=e.get_section_by_name(main).data_size//8
 hist=json.loads((R/'histogram-regions.json').read_text());mapped=[];counts=collections.Counter()
 for n,count in hist['counts']:
  rows=sections['.text' if n>=base else main];idx=n-base if n>=base else n;q=bisect.bisect_right([r['B'] for r in rows],idx)-1;row=rows[q];at=row['line'];match=0<at<=len(src) and src[at-1]==row['text']
  label=next((z.strip().removesuffix(':') for z in reversed(src[:at]) if re.match(r'arm64_l_[0-9a-f]+:',z)),None) if match else None
  mapped.append(dict(B=n,visits=count,P=label,source=row,source_matches=match));counts[label]+=count
 report=dict(source_commit='b6dec997921e00f628249f0c68f5ad44c011cc2a',request=D.name,B_sha256=hashlib.sha256((D/'trusted_arm64.bpf.o').read_bytes()).hexdigest(),captured_prefix_visits=hist['total_visits'],native_sites=[dict(P=n,visits=c,percent=round(100*c/hist['total_visits'],4)) for n,c in counts.most_common()],mapped=mapped)
(R/'mapped-histogram.json').write_text(json.dumps(report,indent=2)+'\n')
for r in report['native_sites'][:12]:print(r)
print('source matches',sum(r['source_matches'] for r in mapped),'/',len(mapped))
