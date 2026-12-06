from pathlib import Path
import collections,re,gzip,tarfile,json,bisect,hashlib
R=Path('/workspaces/kprog-raw/arange109');A=R/'arange109-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  p=out/m.name
  with p.open('wb') as dst:
   import shutil
   shutil.copyfileobj(t.extractfile(m),dst)
identity=json.loads((out/'identity.json').read_text())
assert identity['source_commit']=='47d4053250bfa1f139cb7fe1226aaef1b4416c51'
assert identity['Image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert identity['verify_b_sha256']=='3f6f5697d60044a7aeefc7112d588ad3683fb0194050c7e54616c12ef18c7b8c'
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,line.strip().split(';')[0].strip())
focus=list(range(162028,162040));chosen=list(dict.fromkeys(focus+[n for n,c in counts.most_common(20)]));samples={n:[] for n in chosen};values={n:collections.defaultdict(collections.Counter) for n in chosen};seen={n:set() for n in chosen}
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if not state:continue
  if state not in seen[n] and len(samples[n])<12:seen[n].add(state);samples[n].append(state)
  ms=list(tokens.finditer(state))
  for i,m in enumerate(ms):values[n][m[1]][state[m.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()]+=1
lines=json.loads((R/'btf-lines.json').read_text());offsets=[x['B'] for x in lines]
def mapping(n):
 i=bisect.bisect_right(offsets,n)-1
 return lines[i] if i>=0 else None
regions=collections.Counter()
for n,c in counts.items():
 x=mapping(n);regions[(x['P'],x['line']) if x else (None,None)]+=c
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,identity=identity,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),focus=[],hottest=[],regions=[dict(P=p,line=l,visits=c) for (p,l),c in regions.most_common(20)])
for n in chosen:
 row=dict(B=n,visits=counts[n],instruction=inst.get(n),mapping=mapping(n),sample_states=samples[n],values={k:dict(v.most_common(20)) for k,v in values[n].items()},distinct_values={k:len(v) for k,v in values[n].items()})
 (report['focus'] if n in focus else report['hottest']).append(row)
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
(R/'instruction-counts.tsv').write_text('B\tvisits\tP\tline\n'+''.join(f"{n}\t{c}\t{mapping(n)['P'] if mapping(n) else ''}\t{mapping(n)['line'] if mapping(n) else ''}\n" for n,c in sorted(counts.items())))
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for row in report['focus']:print('B'+str(row['B']),row['visits'],'states',row['distinct_values'])
for row in report['regions'][:5]:print('region',row)
