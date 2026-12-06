from pathlib import Path
import collections, gzip, json, re
R=Path('/home/yunwei37/kprog-verify/arange112-diagnostic')
counts=collections.Counter(); inst={}
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(R/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line.lstrip('\x00'))
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,m[3].split(';')[0].strip())
selected=dict(counts.most_common(24))
selected.update(collections.Counter({n:c for n,c in counts.items() if 166700<=n<167400}).most_common(24))
samples={n:[] for n in selected};seen={n:set() for n in selected}
with gzip.open(R/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line.lstrip('\x00'))
  if not m or int(m[1]) not in selected:continue
  n=int(m[1]);state=line.split(';',1)[1].strip() if ';' in line else ''
  if state and state not in seen[n] and len(seen[n])<80:
   seen[n].add(state);samples[n].append(state)
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
top=[]
for n,c in selected.items():
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 top.append(dict(B=n,visits=c,instruction=inst[n],sample_states=samples[n],differing={k:sorted(v) for k,v in values.items() if len(v)>1}))
ranges=collections.Counter()
for n,c in counts.items():ranges[(n//1024)*1024]+=c
report=dict(diagnostic_only=True,indexed_verdict_unchanged=True,captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),top=top,ranges=[dict(start=n,end=n+1023,visits=c) for n,c in ranges.most_common(16)])
(R/'histogram.json').write_text(json.dumps(report,indent=2)+'\n')
summary={k:v for k,v in report.items() if k!='top'}
summary['top']=[{k:v for k,v in x.items() if k not in ('sample_states','differing')} for x in top]
(R/'analysis-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print('captured visits',report['captured_instruction_visits'],'distinct instructions',report['distinct_instructions'],flush=True)
