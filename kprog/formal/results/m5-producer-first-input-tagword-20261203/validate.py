from pathlib import Path
import json,hashlib,re
d=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal41')
root=Path('/workspaces/repository/kprog/formal')
for label in ['first-input-v2','first-input-prefix-v2','closure']:
 r=json.loads((d/'logs'/(label+'.json')).read_text())
 assert r['exit']==0 and not r['memory_cutoff'],r
 for name,h in r['source_hashes'].items():
  p=Path(name);p=p if p.is_absolute() else root/p
  assert hashlib.sha256(p.read_bytes()).hexdigest()==h,name
q=(d/'logs/closure.log').read_text()
n=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",q,re.M))
assert n==27,n
assert 'sorryAx' not in q and 'Lean.ofReduceBool' not in q
print('27 public axiom queries pass; no sorryAx or Lean.ofReduceBool; compiled source hashes match.')
