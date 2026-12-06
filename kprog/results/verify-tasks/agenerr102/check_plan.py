import sys,json,importlib.util
from pathlib import Path
W=Path(__file__).resolve().parents[4];sys.path.insert(0,str(W/'kprog'))
p=W/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py';sys.path.insert(0,str(p.parent));spec=importlib.util.spec_from_file_location('a64',p);isa=importlib.util.module_from_spec(spec);sys.modules['a64']=isa;spec.loader.exec_module(isa)
m=json.loads(Path('/workspaces/kprog-raw/agenerr98/mapping-index.json').read_text())['native']
text='\n'.join(f'{int(k,16):x}: 00000000 \t{v}' for k,v in sorted(m.items(),key=lambda x:int(x[0],16)))
insns=isa.parse_flat_instructions(text);incoming=set();pred={}
for i in insns:
 if i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.'):
  t=isa.branch_target(i.operands[-1]);incoming.add(t);pred.setdefault(t,set()).add(i.addr)
from verifier_shaping import arm64_counted_region_plan

from dataclasses import replace
import subprocess,types
old=types.ModuleType('baseline_shaping');old.__file__=str(W/'kprog/verifier_shaping.py');sys.modules[old.__name__]=old
exec(compile(subprocess.check_output(['git','show','e9d66b153f:kprog/verifier_shaping.py'],cwd=W,stdin=subprocess.DEVNULL,text=True),old.__file__,'exec'),old.__dict__)
def run(body, predecessors=pred):
 return arm64_counted_region_plan(body,isa=isa,incoming=incoming,predecessors=predecessors)
def structured(plan, body=insns):
 return {body[x[1]].addr for x in plan if isinstance(x,tuple) and x[0]=='branch' and body[x[1]].mnemonic=='cmp'}
plan=run(insns);baseline=old.arm64_counted_region_plan(insns,isa=isa,incoming=incoming,predecessors=pred)
assert 0x507c in structured(plan)
prior=arm64_counted_region_plan(insns,isa=isa,incoming=incoming,predecessors=pred,_skip_byte=True)
assert sum(isinstance(x,str) and 'bpf_for(' in x for x in plan)==43
assert all(x in plan for x in prior if isinstance(x,tuple))
checks={'measured_header_structured':True,'prior_structured_operations_retained':True}
for name,address,changes in [
 ('zero_guard_removed',0x5064,dict(mnemonic='cbnz')),
 ('length_bound_removed',0x4cf0,dict(mnemonic='mov',operands=('w13','w8'))),
 ('counter_not_zero',0x5074,dict(operands=('x11','#0x1'))),
 ('zero_edge_reenters_preheader',0x5064,dict(operands=('w13','5078'))),
]:
 body=[replace(i,**changes) if i.addr==address else i for i in insns]
 assert 0x507c not in structured(run(body),body), name
 checks[name]=True
# A second reaching definition removes the single-predecessor proof.
body=[replace(i,operands=('5064',)) if i.addr==0x5060 else i for i in insns]
assert 0x507c not in structured(run(body),body)
checks['alternate_reaching_path']=True
Path('/workspaces/kprog-raw/agenerr102/plan-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
print(json.dumps(checks))
