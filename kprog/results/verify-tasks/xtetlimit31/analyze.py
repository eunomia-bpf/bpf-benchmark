from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,collections,gzip,json,re,struct
R=Path('/workspaces/kprog-raw/xtetlimit31/diagnostic'); OLD=Path('/workspaces/kprog-raw/xtetlimit30');key='x86_kvm_corpus_20261201_164031_677736-post-13aOPX'
source=(OLD/'trusted_x86.bpf.c').read_text().splitlines(); offsets=[]; offset=None
for line in source:
 m=re.search(r'/\* (0x[0-9a-f]+):',line)
 if m:offset=int(m[1],16)
 offsets.append(offset)
with (OLD/'gen'/key/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;ln=col>>10
   records.append(dict(B=off//8,file=st(file),text=st(line),line=ln,P=offsets[min(ln,len(offsets))-1] if st(file).endswith('.c') and ln else None))
  sections[st(name)]=records
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
 def mapping(n):
  sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];i=bisect.bisect_right([v['B'] for v in rows],idx)-1
  return dict(rows[max(i,0)],B=n)
 mappings={n:mapping(n) for n in range(base+e.get_section_by_name('.text').data_size//8)}
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');counts=collections.Counter();selected={};inst={};token=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
for n,m in mappings.items():
 p=m['P']
 if p in (0x1866,0x1875,0x23d3,0x23d6) or p is not None and 0x22a5<=p<=0x2349:selected[n]=dict(m,states=collections.Counter(),values=collections.defaultdict(collections.Counter))
with (R/'full-state.log').open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.split(';')[0].strip())
  if n not in selected:continue
  entry=selected[n];state=line.split(';',1)[1].strip() if ';' in line else ''
  if len(entry['states'])<256 or state in entry['states']:entry['states'][state]+=1
  ts=list(token.finditer(state))
  for i,t in enumerate(ts):
   val=state[t.end():ts[i+1].start() if i+1<len(ts) else len(state)].strip();vc=entry['values'][t[1]]
   if len(vc)<256 or val in vc:vc[val]+=1
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,request=key,source_commit='3555516932cae943a721ea6e3e286a7f9d9db7e4',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[dict(mappings[n],visits=c,instruction=inst[n]) for n,c in counts.most_common(20)],selected=[])
for n,s in selected.items():
 report['selected'].append(dict(s,B=n,P=hex(s['P']),visits=counts[n],instruction=inst.get(n),states=s['states'].most_common(6),values={k:v.most_common(16) for k,v in s['values'].items()}))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n');print('captured',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for s in report['hotspots'][:8]:print('B',s['B'],'P',hex(s['P']) if s['P'] else None,'visits',s['visits'])
