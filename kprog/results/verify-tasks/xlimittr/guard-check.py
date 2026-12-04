from pathlib import Path
import sys,json,subprocess,types,csv,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-xlimittr');R=Path('/workspaces/kprog-raw/xlimittr')
sys.path.insert(0,str(W/'kprog/x86'));import trusted_specializer as ts;import verifier_shaping as old
src=(W/'kprog/verifier_shaping.py').read_text()
needle='    ranges = x86_scalar_facts(insns, isa=isa)\n    copies = {}'
assert src.count(needle)==1
proposed=src.replace(needle,'    ranges = x86_scalar_facts(insns, isa=isa)\n    header_moves = not any(isa.is_indirect_branch(i) for i in insns)\n    copies = {}')
assert proposed.count('        while header < len(insns):')==1
proposed=proposed.replace('        while header < len(insns):','        while header_moves and header < len(insns):')
new=types.ModuleType('guarded_shaping');new.__file__=str(W/'kprog/verifier_shaping.py');sys.modules[new.__name__]=new;exec(proposed,new.__dict__)
rows=list(csv.DictReader(open('/workspaces/repository/kprog/results/verify-census-x86/20261204T0137Z-fixed-master/verdicts.tsv'),delimiter='	'))
checked=0
for r in rows:
 p=Path(r['B']).parent if r['B'] else None
 if not p or not (p/'trusted_x86.proof.o').exists():continue
 ins,sub,_,_=ts.gen.parse_native_linked_program('trusted_x86',p)
 if sub:continue
 a=old.x86_scalar_copy_loops(ins,isa=ts.gen);b=new.x86_scalar_copy_loops(ins,isa=ts.gen);assert a==b,r['post'];checked+=1
 if r['post']=='post-KItSY6':
  c=list(ins);c[0]=ts.gen.replace(c[0],mnemonic='jmp',operands=('rax',))
  assert 0x12ee in old.x86_scalar_copy_loops(c,isa=ts.gen)
  assert 0x12ee not in new.x86_scalar_copy_loops(c,isa=ts.gen)
data=dict(current_source_sha256=hashlib.sha256(src.encode()).hexdigest(),proposed_source_sha256=hashlib.sha256(proposed.encode()).hexdigest(),identical_copy_tuples=checked,indirect_entry='preserves original representation')
(R/'guard-check.json').write_text(json.dumps(data,indent=2));print(data,flush=True)
