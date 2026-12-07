import gzip,re,json,collections
from pathlib import Path
r=Path('/workspaces/kprog-raw/copyhelper213')
pat=re.compile(r'^(\d+): (.*)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts=collections.Counter(); headers=collections.Counter(); samples=collections.defaultdict(list)
targets={114415,114421,114424,114374,114383}
with gzip.open('/workspaces/kprog-raw/copyhelper212/diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);s=m[2].strip()
  if s.startswith('('):counts[n]+=1
  else:
   headers[n]+=1
   if n in targets and len(samples[n])<64:samples[n].append(s)
out={'counts':counts.most_common(),'header_counts':headers.most_common(),'sampled_heads':{}}
for n,states in samples.items():
 values=collections.defaultdict(set)
 for s in states:
  matches=list(tokens.finditer(s))
  for i,m in enumerate(matches):values[m[1]].add(s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)].strip())
 out['sampled_heads'][n]={'samples':states,'differing':{k:sorted(v) for k,v in values.items() if len(v)>1},'stable':{k:next(iter(v)) for k,v in values.items() if len(v)==1},'count':headers[n]}
(r/'loop-states.json').write_text(json.dumps(out,indent=2)+'\n')
for n,d in out['sampled_heads'].items():
 print('B',n,'full states',d['count'],'sampled',len(d['samples']),'varying',','.join(d['differing']))
print('instruction leaders',counts.most_common(3),'full-state leaders',headers.most_common(5))
