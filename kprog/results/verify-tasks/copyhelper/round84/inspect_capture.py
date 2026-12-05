from pathlib import Path
from collections import Counter,defaultdict
import gzip,json,re
root=Path('/workspaces/kprog-raw/copyhelper83/diagnostic')
report=json.loads((root/'histogram.json').read_text())
targets={x['B'] for x in report['hotspots'] if x['differing']}
values={n:defaultdict(Counter) for n in targets};counts=Counter();patterns={}
pat=re.compile(r'^(\d+): \([a-f0-9]{2}\)');token=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
with gzip.open(root/'full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m: continue
  n=int(m[1]); counts[n]+=1
  if n not in targets:continue
  state=line.split(';',1)[1].strip() if ';' in line else ''; matches=list(token.finditer(state))
  for i,t in enumerate(matches):values[n][t[1]][state[t.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()]+=1
out=[]
source=Path('/var/tmp/kprog-tmp/copyhelper83/source.c').read_text().splitlines()
for h in report['hotspots']:
 if h['B'] not in targets:continue
 row={k:v for k,v in h.items() if k not in ['sample_states','differing','file']}
 row['source_text_matches']=source[h['line']-1]==h['text']; row['values']={}
 for k,c in values[h['B']].items():
  nums=[int(v) for v in c if re.fullmatch(r'-?\d+',v)]
  norm=Counter()
  for v,n in c.items():norm[re.sub(r'(?<=id=)\d+','*',v)]+=n
  row['values'][k]=dict(distinct=len(c),normalized_values=dict(norm) if len(norm)<20 else None,examples=list(c)[:2]+list(c)[-2:])
  if nums:row['values'][k].update(min=min(nums),max=max(nums),stride=__import__('functools').reduce(__import__('math').gcd,[b-a for a,b in zip(sorted(nums),sorted(nums)[1:])],0))
 out.append(row)
r=dict(source_commit=report['source_commit'],requests=report['requests'],diagnostic_only=True,captured_visits=sum(counts.values()),distinct_instructions=len(counts),hotspots=out)
Path('/workspaces/kprog-raw/copyhelper84/instruction-evidence.json').write_text(json.dumps(r,indent=2)+'\n')
for row in out:
 print('B'+str(row['B']), 'P',row['P'],'visits',row['visits'],'matches',row['source_text_matches'],'values', {k:{a:b for a,b in v.items() if a!='examples'} for k,v in row['values'].items()})
