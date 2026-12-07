import collections,gzip,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xframe162')
exec((R/'live_values.py').read_text().split("d=json.loads((R/")[0])
locations=['R5','fp-264','fp-280','fp-296','fp-416']
origins={}; valid=False; counts={x:collections.Counter() for x in locations}
with gzip.open('/workspaces/kprog-raw/xframe161/diagnostic/full-state.log.gz','rt',errors='replace') as stream:
 for line in stream:
  if re.match(r'^from \d+ to \d+: ',line):origins={};valid=True;continue
  m=re.match(r'^(\d+): \(',line)
  if not m:continue
  b=int(m[1]);rd,wr,call=effects(b)
  if b==329161 and valid:
   for loc in locations:
    keys=[loc] if loc.startswith('R') else ['fp'+str(i) for i in range(int(loc[2:]),int(loc[2:])+8)]
    counts[loc][tuple(sorted({origins.get(k,'snapshot') for k in keys},key=str))]+=1
  if valid:
   for k in wr:origins[k]=b
  op,regs,off,imm=ins[b]
  if call or op&7 in (2,3) and regs&15!=10:valid=False
result=[]
for loc,c in counts.items():
 rows=[]
 for defs,n in c.most_common(12):
  rows.append(dict(observations=n,definitions=[mapping(i) if isinstance(i,int) else i for i in defs]))
 result.append(dict(location=loc,observed_definition_sets=len(c),definitions=rows))
(R/'value-origin-evidence.json').write_text(json.dumps(dict(scope='Last machine definition observed since the retained full branch snapshot; snapshot means the defining instruction is outside reconstruction coverage. Source origins use the nearest matching rendered statement and native comment, not a full symbolic equivalence proof.',locations=result),indent=2)+'\n')
for x in result:print(x['location'],[(r['observations'],[q['B'] if isinstance(q,dict) else q for q in r['definitions']]) for r in x['definitions'][:3]])
