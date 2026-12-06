from pathlib import Path
import gzip,json,re,collections
R=Path('/workspaces/kprog-raw/arange117');P=Path('/workspaces/kprog-raw/arange115/diagnostic/full-state.log.gz')
selected={165627:'R0',165630:'R1',165632:'R3',165633:'R4',165635:'R4',165640:'R2'}
counts={n:collections.Counter() for n in selected};ids={n:set() for n in selected};pat=re.compile(r'^(\d+): \(');tokens=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');idpat=re.compile(r'(?:(?:ref_obj_)?id)=\d+,?')
with gzip.open(P,'rt',errors='replace') as f:
 for line in f:
  m=pat.match(line)
  if not m or int(m[1]) not in selected:continue
  n=int(m[1]);state=line.split(';',1)[1] if ';' in line else '';ms=list(tokens.finditer(state))
  for i,m in enumerate(ms):
   if m[1].removesuffix('_w')!=selected[n]:continue
   value=state[m.end():ms[i+1].start() if i+1<len(ms) else len(state)].strip();ids[n].update(re.findall(r'(?<!\w)id=(\d+)',value));value=idpat.sub('',value).replace('(,','(').replace(',)',')');counts[n][value]+=1
out=dict(request='3JT6pR',source_commit='9fc9765c33',native_P='0xbf8',normalization='remove scalar identity numbers; retain bounds and var_off',records=[dict(B=n,register=selected[n],reported_states=sum(c.values()),distinct_scalar_ids=len(ids[n]),normalized_ranges=[dict(state=v,visits=k) for v,k in c.most_common()]) for n,c in counts.items()])
(R/'source-range-counts.json').write_text(json.dumps(out,indent=2)+'\n')
for v in out['records']:print(v['B'],v['register'],v['reported_states'],'states',v['distinct_scalar_ids'],'ids',str(v['normalized_ranges'][:4])[:1000])
