import gzip
from pathlib import Path
import collections,re,json
r=Path('/workspaces/kprog-raw/copyhelper195');p=r/'diagnostic/full-state.log'
definitions=collections.defaultdict(collections.Counter);last={};counts=collections.Counter();forms=collections.defaultdict(collections.Counter);rawforms=collections.defaultdict(collections.Counter); visits=[]
pat=re.compile(r'^(\d+): \('); tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)='); ids=re.compile(r'id=\d+')
with (p.open(errors='replace') if p.exists() else gzip.open(str(p)+'.gz','rt',errors='replace')) as f:
 for l in f:
  m=pat.match(l)
  if m:
   counts[int(m[1])]+=1
   store=re.match(r'^\d+: \([0-9a-f]+\) \*\(u(?:8|16|32|64) \*\)\(r10 (-48|-296)\)',l)
   if store:last[store[1]]=int(m[1])
   if int(m[1])==286939:
    for k,v in last.items():definitions[k][v]+=1
  if not ((m and 286939<=int(m[1])<=286949) or re.search(r' 286939: R',l)):continue
  at=l.find(';');state=l[at+1:] if at>=0 else l
  matches=list(tok.finditer(state))
  if not matches:continue
  if len(visits)<5:visits.append(l.strip())
  for i,m in enumerate(matches):
   value=state[m.end():matches[i+1].start() if i+1<len(matches) else len(state)].strip()
   forms[m[1]][ids.sub('id=*',value)]+=1;rawforms[m[1]][value]+=1
out=dict(last_logged_stores={k:v.most_common(8) for k,v in definitions.items()},source_commit='00348ccb7afea302aa8614dda3ff5da24c9e8594',diagnostic_only=True,original_verdict='refused',captured_instruction_visits=sum(counts.values()),distinct_instructions=len(counts),region_visits=sum(c for n,c in counts.items() if 286939<=n<=286949),hotspots=counts.most_common(15),region_forms={k:dict(distinct=len(v),with_ids=len(rawforms[k]),forms=v.most_common(12)) for k,v in sorted(forms.items(),key=lambda kv:-len(kv[1]))},samples=visits)
(r/'state-forms.json').write_text(json.dumps(out,indent=2)+'\n')
print('last logged stores',out['last_logged_stores']);print('captured',out['captured_instruction_visits'],'region',out['region_visits']);print('hotspots',out['hotspots'][:5]);print('forms',[(k,v['distinct']) for k,v in list(out['region_forms'].items())[:8]])
