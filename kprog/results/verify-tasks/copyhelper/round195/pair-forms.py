import gzip
from pathlib import Path
import json,re,collections
r=Path('/workspaces/kprog-raw/copyhelper195');tok=re.compile(r'(R\d+(?:_w)?|fp-\d+(?:_w)?)=');counts=collections.Counter();samples=[]
p=r/'diagnostic/full-state.log'
with (p.open(errors='replace') if p.exists() else gzip.open(str(p)+'.gz','rt',errors='replace')) as f:
 for l in f:
  if not re.search(r' 286939: R',l):continue
  matches=list(tok.finditer(l));values={m[1]:l[m.end():matches[i+1].start() if i+1<len(matches) else len(l)].strip() for i,m in enumerate(matches)}
  if not all(k in values for k in ['fp-48','fp-296']):continue
  a,b=values['fp-48'],values['fp-296'];counts['full_boundary_states']+=1;counts['equal_forms' if a==b else 'different_forms']+=1
  if len(samples)<4:samples.append({'fp-48':a,'fp-296':b})
(r/'pair-forms.json').write_text(json.dumps(dict(counts=dict(counts),samples=samples),indent=2)+'\n');print(dict(counts))
