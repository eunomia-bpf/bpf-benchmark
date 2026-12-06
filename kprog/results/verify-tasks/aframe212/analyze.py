from pathlib import Path
import collections,re,gzip,tarfile,json
R=Path('/workspaces/kprog-raw/aframe212');A=R/'aframe212-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
identity=json.loads((out/'identity.json').read_text())
assert identity['request']=='arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r'
assert identity['source_commit']=='b6ed7bcda42aed3f0a809179c6ca0752e1bd0717'
assert identity['B_sha256']=='c3dfa7d4247ed4f6032e71b40599a8c57fcbc9060d15f9b11b94a5536032dfaa'
assert identity['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
top=counts.most_common(12)+collections.Counter({n:c for n,c in counts.items() if n<41816}).most_common(12);top=list(dict(top).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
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
for v in report['top'][:3]+[v for v in report['top'] if v['B']<41816][:3]:print('B'+str(v['B']),'visits',v['visits'],'differing',','.join(v['differing']))
