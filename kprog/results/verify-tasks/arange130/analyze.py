from pathlib import Path
import collections,re,gzip,tarfile,json
R=Path('/workspaces/kprog-raw/arange130');A=R/'arange130-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
top=counts.most_common(12)+collections.Counter({n:c for n,c in counts.items() if n<19218}).most_common(12);top=list(dict(top).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report={'diagnostic_only':True,'captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'top':[]}
for n,c in top:
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 differing={k:sorted(v) for k,v in values.items() if len(v)>1}
 report['top'].append({'B':n,'visits':c,'instruction':inst[n],'sample_states':samples[n],'differing':differing})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('prefix visits',report['captured_instruction_visits'],'distinct instructions',report['distinct_instructions'])
for v in report['top'][:3]+[v for v in report['top'] if v['B']<19218][:3]:print('B'+str(v['B']),'visits',v['visits'],'differing',','.join(v['differing']))

# Map the captured instruction visits using retained debug records and the
# compact native-line map; no source rendering or new bytecode is required.
import struct,bisect
from elftools.elf.elffile import ELFFile
obj=Path('/workspaces/kprog-raw/arange129/gen/arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR/trusted_arm64.bpf.o')
with obj.open('rb') as f:
 e=ELFFile(f);b=e.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
 def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
 x=e.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);pos=h[3]+h[6];end=pos+h[7];size=struct.unpack_from('<I',x,pos)[0];pos+=4;rows=[]
 while pos<end:
  name,num=struct.unpack_from('<II',x,pos);pos+=8
  for _ in range(num):
   off,fn,ln,lc=struct.unpack_from('<IIII',x,pos);pos+=size
   if st(name)=='kprobe/trusted':rows.append(dict(B=off//8,file=st(fn),text=st(ln),line=lc>>10))
 native=json.loads((R/'native-line-map.json').read_text())
 for item in report['top']:
  i=bisect.bisect_right([a['B'] for a in rows],item['B'])-1
  if i<0:continue
  item['source']=rows[i]
  if rows[i]['file'].endswith('.c'):
   j=bisect.bisect_right([a['line'] for a in native],rows[i]['line'])-1
   if j>=0:item['P']=native[j]['P']
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'diagnostic-analyzed.done').write_text('complete\n')
