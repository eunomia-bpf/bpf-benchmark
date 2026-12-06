from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/aframe158');c=collections.Counter();states=collections.defaultdict(collections.Counter);pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(R/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m and 11550<=int(m[1])<=12150:
   n=int(m[1]);c[n]+=1;state=l.split(';',1)[1].strip() if ';' in l else '';states[n][state]+=1
out={'instructions':[]}
for n in c:
 fields=collections.defaultdict(collections.Counter)
 for state,count in states[n].items():
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):fields[m[1]][state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()]+=count
 out['instructions'].append({'B':n,'visits':c[n],'distinct_state_lines':len(states[n]),'fields':{k:dict(v) for k,v in fields.items()}})
(R/'store-states.json').write_text(json.dumps(out,indent=2)+'\n')
for row in out['instructions']:
 if row['B'] not in [11689,11717,11719,11723,11725,11743,11747,11764,11781,11783,11808,11809,11810,11811,11812]:continue
 print('B',row['B'],'visits',row['visits'],'states',row['distinct_state_lines'],'field_alternatives',{k:len(v) for k,v in row['fields'].items()})
