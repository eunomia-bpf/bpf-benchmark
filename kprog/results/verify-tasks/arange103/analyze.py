from pathlib import Path
import collections,re,gzip,tarfile,json
R=Path('/workspaces/kprog-raw/arange103');A=R/'arange103-diagnostic-result.tar.gz';out=R/'diagnostic';out.mkdir(exist_ok=True)
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  if not (out/m.name).exists(): (out/m.name).write_bytes(t.extractfile(m).read())
p=out/'full-state.log.gz';counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
top=counts.most_common(24)+[(n,counts[n]) for n in range(161896,161910)];top=list(dict(top).items());samples={n:[] for n,c in top};seen={n:set() for n,c in top};tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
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
 report['top'].append({'B':n,'visits':c,'instruction':inst.get(n, 'not present in captured log'),'sample_states':samples[n],'differing':differing})
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
bins=collections.Counter()
for n,c in counts.items(): bins[n//64*64]+=c
report['hot_ranges']=[{'first':n,'last':n+63,'visits':c} for n,c in bins.most_common(12)]
report['all_instruction_counts']={str(n):c for n,c in counts.items()}
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct',report['distinct_instructions'])
for v in report['top'][:4]+[v for v in report['top'] if 161896 <= v['B'] <=161909]: print('B'+str(v['B']),'visits',v['visits'],'differing',','.join(v['differing']))
