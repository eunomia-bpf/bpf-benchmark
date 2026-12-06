from pathlib import Path
import collections,re,gzip,json
R=Path('/workspaces/kprog-raw/atetframe221');targets={75833,75835,75836,28630,28938,24181,24429,24673,25935,27977,28464};pat=re.compile(r'^(\d+): \([a-f0-9]{2}\)');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
samples=collections.defaultdict(list);seen=collections.defaultdict(set);counts=collections.Counter()
with gzip.open(R/'full-state.log.gz','rt',errors='replace') as f:
 for l in f:
  m=pat.match(l)
  if m and int(m[1]) in targets:
   n=int(m[1]);counts[n]+=1
   if ';' in l:
    state=l.split(';',1)[1].strip()
    if state and state not in seen[n]:
     seen[n].add(state)
     if len(samples[n])<32:samples[n].append(state)
rows=[]
for n in sorted(targets):
 values=collections.defaultdict(set)
 for state in samples[n]:
  matches=list(tokens.finditer(state))
  for i,m in enumerate(matches):values[m[1]].add(state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip())
 rows.append({'B':n,'retained_visits':counts[n],'distinct_inline_states':len(seen[n]),'sample_cap':32,'sampled_states':samples[n],'differing':{k:sorted(v) for k,v in values.items() if len(v)>1}})
(R/'state-samples.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:print(r['B'],r['retained_visits'],r['distinct_inline_states'],','.join(r['differing']))
