from pathlib import Path
import gzip,re,collections,json,bisect
R=Path('/workspaces/kprog-raw/xtetlimit77');OLD=Path('/workspaces/kprog-raw/xtetlimit76')
points={37637,37639,37653,37659,39022,39033}
pattern=re.compile(rb'^(\d+): \(([a-f0-9]{2})\) (.*)')
tokens=re.compile(r'(R\d+(?:_[wD])?|fp-\d+(?:_[wD])?)=')
fields=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));full=collections.defaultdict(collections.Counter);insns={}
with gzip.open(OLD/'diagnostic/full-state.log.gz','rb') as f:
 for raw in f:
  a=pattern.match(raw)
  if not a or int(a[1]) not in points:continue
  n=int(a[1]);line=raw.decode(errors='replace').strip();instruction,_,state=line.partition(';')
  insns[n]=instruction;state=re.sub(r'id=\d+','id=*',state.strip());full[n][state]+=1
  ts=list(tokens.finditer(state))
  for i,t in enumerate(ts):
   v=state[t.end():ts[i+1].start() if i+1<len(ts) else len(state)].strip();fields[n][t[1]][v]+=1
m=sorted(json.loads((OLD/'all-source-mappings.json').read_text()),key=lambda x:x['B']);ix=[r['B'] for r in m]
out={str(n):dict(instruction=insns.get(n),mapping=m[bisect.bisect_right(ix,n)-1],visits=sum(full[n].values()),distinct_normalized_annotations=len(full[n]),fields={k:dict(c) for k,c in fields[n].items()}) for n in points}
(R/'cache-state-join.json').write_text(json.dumps(out,indent=2)+'\n')
for n in sorted(points):
 row=out[str(n)];print('B'+str(n),'visits',row['visits'],'annotation classes',row['distinct_normalized_annotations'],'varying fields',sum(len(v)>1 for v in row['fields'].values()))
