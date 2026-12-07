"""Summarize native restore checkpoints in the candidate's first load log."""
import bisect,collections,gzip,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/atetframe257')
m=json.loads((R/'source-map.json').read_text());rows=m['sections'][m['main']];starts=[r['B'] for r in rows]
def loc(n):return rows[bisect.bisect_right(starts,n)-1]
full=collections.defaultdict(collections.Counter)
log=R/'results/atetframe257-001/full-state.log.gz'
with gzip.open(log,'rt',errors='replace') as f:
 for line in f:
  match=re.match(r'^from (\d+) to (\d+)(?: \(speculative execution\))?: (R\d.*)',line)
  if match:
   n=int(match[2]);p=loc(n).get('P')
   if p in ('0x1910','0x1918'):full[n][match[3].strip()]+=1
out=[]
for n,c in sorted(full.items()):
 fields=collections.defaultdict(set)
 for s in c:
  pieces=re.split(r'\b(R\d+(?:_[wl])?|fp-\d+)=',s)
  for i in range(1,len(pieces),2):fields[pieces[i]].add(pieces[i+1].strip())
 out.append(dict(B=n,P=loc(n).get('P'),text=loc(n)['text'],records=sum(c.values()),distinct_complete_states=len(c),varying_fields={k:len(v) for k,v in fields.items() if len(v)>1}))
(R/'candidate-checkpoint-states.json').write_text(json.dumps(dict(scope='Rotating log retained from the first indexed load; checkpoint B indices belong to the candidate only.',source_commit=m['source_commit'],B_sha256=m['B_sha256'],checkpoints=out),indent=2)+'\n')
print('checkpoint entries',len(out))
for p in ('0x1910','0x1918'):
 v=[x for x in out if x['P']==p];print(p,'entries',len(v),'distinct-state counts',sorted({x['distinct_complete_states'] for x in v}))
