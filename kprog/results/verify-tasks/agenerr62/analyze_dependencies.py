from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/agenerr62')
targets=set(range(21240,21248))|set(range(21294,21301))
pat=re.compile(r'^(\d+): \(([a-f0-9]{2})\) (.*)')
tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
counts=collections.Counter();values=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));inst={};pairs=collections.Counter()
with gzip.open('/workspaces/kprog-raw/agenerr60/diagnostic61/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in targets:continue
  n=int(m[1]);counts[n]+=1;inst[n]=line.split(';',1)[0].strip()
  state=line.split(';',1)[1].strip() if ';' in line else ''; ms=list(tokens.finditer(state));row={}
  for i,t in enumerate(ms):
   k=t[1].removesuffix('_w');v=state[t.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()
   if k in {'R1','R2','R6','R8','R9','fp-40','fp-208'}:
    values[n][k][v]+=1;row[k]=v
  if n==21298:pairs[json.dumps(row,sort_keys=True)]+=1
out={'source_capture':'/workspaces/kprog-raw/agenerr60/diagnostic61/full-state.log.gz','instructions':{n:{'count':counts[n],'instruction':inst[n],'values':{k:dict(v) for k,v in values[n].items()}} for n in sorted(counts)},'B21298_joint':dict(pairs)}
(R/'pointer-dependencies.json').write_text(json.dumps(out,indent=2)+'\n')
print('mapped',len(counts),'instructions; records',sum(counts.values()))
for n in sorted(counts):print(n,counts[n], {k:len(v) for k,v in values[n].items()})
