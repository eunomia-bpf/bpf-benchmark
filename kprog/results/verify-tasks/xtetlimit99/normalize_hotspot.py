import collections,gzip,hashlib,json,re
from pathlib import Path
R=Path('/workspaces/kprog-raw/xtetlimit99')
pat=re.compile(r'^(374[3-5][0-9]|37460): (.*)')
tokens=re.compile(r'(?<!\w)(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
ids=re.compile(r'\b(id|ref_obj_id)=\d+')
rows={}
for n in range(37437,37461):
 for kind in ['pre_state','post_annotation']:
  rows[n,kind]=dict(exact=set(),normalized=set(),visits=0,values=collections.defaultdict(collections.Counter))
p=R/'diagnostic/full-state.log'
reader=p.open if p.exists() else lambda **kw:gzip.open(str(p)+'.gz','rt',**kw)
with reader(errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m:continue
  n=int(m[1]);body=m[2]
  kind='post_annotation' if body.startswith('(') else 'pre_state'
  state=body.split(';',1)[1].strip() if kind=='post_annotation' and ';' in body else body.strip()
  row=rows[n,kind];row['visits']+=1;row['exact'].add(hashlib.sha256(state.encode()).hexdigest())
  state=ids.sub(r'\1=#',state);row['normalized'].add(hashlib.sha256(state.encode()).hexdigest())
  ms=list(tokens.finditer(state))
  for i,t in enumerate(ms):
   if t[1] in ['R1','R2','R3','R4','R5','R6','R7','R8','R9','fp-320','fp-376','fp-488']:
    row['values'][t[1]][state[t.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip()]+=1
out=[]
for (n,kind),v in rows.items():
 out.append(dict(B=n,kind=kind,visits=v['visits'],exact=len(v['exact']),normalized=len(v['normalized']),variables={k:dict(distinct=len(c),counts=dict(c)) for k,c in v['values'].items()}))
(R/'hotspot-signatures.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps([dict(B=x['B'],kind=x['kind'],visits=x['visits'],normalized=x['normalized'],variables={k:v['distinct'] for k,v in x['variables'].items()}) for x in out]))
