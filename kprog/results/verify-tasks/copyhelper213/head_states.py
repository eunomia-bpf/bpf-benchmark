import gzip,re,json,collections
from pathlib import Path
r=Path('/workspaces/kprog-raw/copyhelper213');targets={114415,114418,114419,114421,114424,114374,114383}
pat=re.compile(r'^(?:from \d+ to )?(\d+): (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts=collections.Counter();values=collections.defaultdict(lambda:collections.defaultdict(set));examples={}
with gzip.open('/workspaces/kprog-raw/copyhelper212/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in targets:continue
  n=int(m[1]);state=m[2]
  if state.startswith('('):
   if ';' not in state:continue
   state=state.split(';',1)[1]
  fields=list(tokens.finditer(state))
  if not fields:continue
  counts[n]+=1
  if n not in examples:examples[n]=state.strip()
  for j,field in enumerate(fields):
   v=state[field.end():fields[j+1].start() if j+1<len(fields) else len(state)].strip()
   if len(values[n][field[1]])<256:values[n][field[1]].add(v)
out={str(n):dict(state_records=counts[n],first=examples[n],varying={k:sorted(v) for k,v in fields.items() if len(v)>1},stable={k:next(iter(v)) for k,v in fields.items() if len(v)==1}) for n,fields in values.items()}
(r/'head-states.json').write_text(json.dumps(out,indent=2)+'\n')
for n,d in out.items():print(n,d['state_records'],','.join(d['varying']))
