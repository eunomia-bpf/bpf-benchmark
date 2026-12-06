"""Trace retained scalar interval definitions without another program load."""
import collections, gzip, json, re
from pathlib import Path
root=Path('/workspaces/kprog-raw/copyhelper129')
src=Path('/workspaces/kprog-raw/copyhelper127/diagnostic/full-state.log.gz')
pcs={122736,122737,122738,122746,122747,122748,122777,125895}
insn=re.compile(r'^(\d+): \(([0-9a-f]{2})\)')
token=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
def fields(t):
 m=list(token.finditer(t));d={}
 for j,x in enumerate(m):
  v=t[x.end():m[j+1].start() if j+1<len(m) else len(t)].strip()
  v=re.sub(r'\bid=\d+,?', '', v)
  v=re.sub(r'^P(?=(?:scalar\(|0x|[0-9-]))','',v)
  d[x[1]]=v
 return d
posts={pc:collections.Counter() for pc in pcs}; visits=collections.Counter()
triples=collections.Counter(); prior={}
with gzip.open(src,'rt',errors='replace') as stream:
 for line in stream:
  m=insn.match(line)
  if not m:continue
  pc=int(m[1])
  if pc in pcs:
   visits[pc]+=1
   d=fields(line.split(';',1)[1] if ';' in line else '')
   posts[pc][json.dumps(d,sort_keys=True)]+=1
   if pc==122746:prior=d
   if pc==122747:triples[(prior.get('R1'),d.get('R3'),d.get('R1'))]+=1
report=dict(source_commit='74134bdd449cba86c6efd66358e49c30e7ea74ba',capture=str(src),
 visits=dict(visits),posts={str(pc):[dict(fields=json.loads(k),visits=v) for k,v in rows.items()] for pc,rows in posts.items()},
 additions=[dict(base=a,previous_length=b,result=c,visits=n) for (a,b,c),n in triples.items()])
(root/'definition-states.json').write_text(json.dumps(report,indent=2)+'\n')
print('visits',dict(visits))
print('addition classes',len(triples),'observed additions',sum(triples.values()))
print('input length classes',len({b for a,b,c in triples}))
print('input base classes',len({a for a,b,c in triples}))
print('output offset classes',len({c for a,b,c in triples}))
