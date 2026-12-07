from pathlib import Path
import collections,gzip,json,re
R=Path('/workspaces/kprog-raw/atetframe280')
p=Path('/workspaces/kprog-raw/atetframe276/results/atetframe276-001/full-state.log.gz')
pat=re.compile(r'^(\d+): \([a-f0-9]{2}\) '); tokens=re.compile(r'\b(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts=collections.Counter(); forms=collections.defaultdict(collections.Counter); examples=[]; total=0; distinct=collections.Counter()
with gzip.open(p,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);total+=1;distinct[n]+=1
  if not 7789<=n<=8001:continue
  counts[n]+=1
  if n!=7821:continue
  if len(examples)<3:examples.append(line.rstrip())
  state=line.split(';',1)[1] if ';' in line else ''
  ms=list(tokens.finditer(state))
  for i,x in enumerate(ms):forms[x[1]][state[x.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()]+=1
report=dict(capture=str(p),captured_instruction_records=total,distinct_instructions=len(distinct),release_visits=sum(counts.values()),B7821_visits=counts[7821],region_counts=dict(counts),forms={k:dict(v) for k,v in forms.items()},examples=examples)
report['form_counts']={k:len(v) for k,v in forms.items()}
(R/'state-analysis.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ['captured_instruction_records','distinct_instructions','release_visits','B7821_visits','form_counts']}))
print('\n'.join(examples)[:3500])
