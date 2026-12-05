from pathlib import Path
import collections,re,json
R=Path('/workspaces/kprog-raw/xtetlimit14/diagnostic')
counts=collections.Counter();inst={};pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with (R/'full-state.log').open(errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m:
   n=int(m[1]);counts[n]+=1;inst.setdefault(n,l.strip().split(';')[0].strip())
top=counts.most_common(12);samples={n:[] for n,c in top};seen={n:set() for n,c in top}
with (R/'full-state.log').open(errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m or int(m[1]) not in samples:continue
  n=int(m[1]);state=l.split(';',1)[1].strip() if ';' in l else ''
  if state and state not in seen[n] and len(seen[n])<80:seen[n].add(state);samples[n].append(state)
report={'diagnostic_only':True,'source_commit':'3bceb6ada3e87ccdd03b85333ccf493f74c8a31c','captured_instruction_visits':sum(counts.values()),'distinct_instructions':len(counts),'top':[dict(B=n,visits=c,instruction=inst[n],sample_states=samples[n]) for n,c in top]}
(R/'histogram.json').write_text(json.dumps(report,indent=2)+chr(10))
print('visits',report['captured_instruction_visits'],'distinct',len(counts))
for n,c in top[:4]:print('B',n,'visits',c,inst[n])
