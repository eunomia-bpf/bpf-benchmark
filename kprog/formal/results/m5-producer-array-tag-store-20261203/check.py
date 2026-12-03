from pathlib import Path
import json,re
p=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal44')
s=(p/'logs/closure.log').read_text(); r=json.loads((p/'logs/closure.json').read_text())
assert r['exit']==0 and not r['memory_cutoff']
queries=len(re.findall("^'[^']+' (?:depends on axioms:|does not depend on any axioms)",s,re.M))
assert queries==39 and 'sorryAx' not in s and 'Lean.ofReduceBool' not in s
allowed={'propext','Classical.choice','Quot.sound','CC.externalFunctionsSem','CC.inlineAssemblySem'}
for axioms in re.findall(r'depends on axioms: \[(.*?)\]',s,re.S):
 assert set(re.findall(r'(?:CC\.)?[A-Za-z][A-Za-z0-9_.]*',axioms))<=allowed
print('closure: 39 queries pass; no sorryAx, Lean.ofReduceBool or new axiom')
