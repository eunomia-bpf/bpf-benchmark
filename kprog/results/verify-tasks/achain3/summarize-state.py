from pathlib import Path
import re,collections,gzip,json
r=Path('/workspaces/kprog-raw/achain3');p=r/'diagnostic/full-state.log.gz';counts=collections.Counter();ins={};samples=collections.defaultdict(set)
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
with gzip.open(p,'rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if not m:continue
  n=int(m[1]);counts[n]+=1;ins.setdefault(n,l.strip().split(';')[0]);state=l.split(';',1)[-1].strip();state=re.sub(r'(?:id|ref_obj_id|refs)=\d+','identity',state)
  if len(samples[n])<10:samples[n].add(state)
top=collections.Counter({n:c for n,c in counts.items() if n<28492}).most_common(10)
a=dict(main_instructions=28492,total_captured_visits=sum(counts.values()),B14834_visits=counts[14834],main_top=[dict(B=n,visits=c,instruction=ins[n],samples=sorted(samples[n])) for n,c in top])
(r/'state-summary.json').write_text(json.dumps(a,indent=2)+chr(10))
print('captured',a['total_captured_visits'],'B14834 visits',a['B14834_visits'])
for n,c in top[:6]:print('B'+str(n),c,ins[n], 'state', sorted(samples[n])[0][:220])
