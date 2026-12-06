from pathlib import Path
import gzip,re,json,collections
R=Path('/workspaces/kprog-raw/arange94');D=Path('/workspaces/kprog-raw/arange93')
token=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=')
visits=0;parent='';raw=collections.Counter();normalized=collections.Counter();values=collections.defaultdict(collections.Counter);equality=collections.Counter()
def normal(s):
 ids={}
 def sub(m):
  n=m[1]
  if n not in ids:ids[n]=len(ids)+1
  return 'id='+str(ids[n])
 return re.sub(r'id=(\d+)',sub,s)
with gzip.open(D/'diagnostic/full-state.log.gz','rt',errors='replace') as f:
 for line in f:
  if 'parent state regs=' in line:parent=line.split('stack=:',1)[-1].strip()
  if not line.startswith('151892: (79)'):continue
  visits+=1;raw[parent]+=1;normalized[normal(parent)]+=1
  ms=list(token.finditer(parent));state={m[1]:parent[m.end():ms[i+1].start() if i+1<len(ms) else len(parent)].strip() for i,m in enumerate(ms)}
  for k,v in state.items():values[k][re.sub(r'id=\d+,?','',v)]+=1
  equality[str(state.get('R6')==state.get('fp-312'))]+=1
result=dict(request='post-3JT6pR',source_commit='334bc791b2f8b8341658e5397dd199238af77f3f',checkpoint='last logged parent state before B151892 after the release-loop backedge; checkpoint is not a complete state at the mask',visits=visits,parent_distinct_raw=len(raw),parent_distinct_with_local_id_renumbering=len(normalized),R6_equals_fp312=dict(equality),fields={k:dict(v) for k,v in values.items()},field_multiplicities={k:len(v) for k,v in values.items()})
(R/'parent-state-summary.json').write_text(json.dumps(result,indent=2)+'\n')
print('mask-region entries',visits,'parent distinct raw',len(raw),'locally renumbered',len(normalized))
for k,v in sorted(values.items(),key=lambda kv:len(kv[1]),reverse=True)[:12]:print(k,'distinct',len(v),'top',str(v.most_common(2))[:220])
