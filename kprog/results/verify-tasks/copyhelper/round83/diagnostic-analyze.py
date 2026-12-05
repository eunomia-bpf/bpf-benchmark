from pathlib import Path
from elftools.elf.elffile import ELFFile
import bisect,collections,json,re,struct
R=Path('/workspaces/kprog-raw/copyhelper83/diagnostic')
obj=Path('/workspaces/kprog-raw/copyhelper81/gen-x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/trusted_x86.bpf.o')
with obj.open('rb') as f:
 e=ELFFile(f); b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i): return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
 while p<end:
  name,num=struct.unpack_from('<II',x,p);p+=8;rows=[]
  for _ in range(num):
   off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;rows.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
  sections[st(name)]=rows
 main=next(s for s in sections if s!='.text');base=e.get_section_by_name(main).data_size//8
source=Path('/var/tmp/kprog-tmp/copyhelper83/source.c').read_text().splitlines()
def mapb(n):
 sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];r=dict(rows[bisect.bisect_right([v['B'] for v in rows],idx)-1]);r['B']=n
 if r['file'].endswith('.c'):
  at=min(r['line'],len(source));r['P']=next((v.strip() for v in reversed(source[:at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
 return r
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');counts=collections.Counter();inst={}
p=R/'full-state.log'
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m: n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.split(';')[0].strip())
top=counts.most_common(20);samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with p.open('rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples: continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<100: seen[n].add(state);samples[n].append(state)
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,requests=['post-fg2gAp','post-vGBOlO'],source_commit='225c923d062e9fffded89eeb79e128cadc31ae17',log_bytes=p.stat().st_size,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=[])
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches): values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['hotspots'].append(dict(**mapb(n),visits=c,instruction=inst[n],sample_states=samples[n],differing=differing))
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
small=dict(report);small['hotspots']=[{k:v for k,v in h.items() if k not in ['sample_states','differing']}|dict(differing_registers_or_slots=list(h['differing'])) for h in report['hotspots']]
(R/'summary.json').write_text(json.dumps(small,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for h in small['hotspots'][:6]: print('B'+str(h['B']),'visits',h['visits'],'P',h.get('P'),'varying',','.join(h['differing_registers_or_slots']))
