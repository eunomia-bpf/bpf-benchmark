import json,sys,random
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xhelparg10/kprog/x86')
import trusted_specializer as ts
from verifier_shaping import x86_scalar_copy_loops,x86_component_remainders
p=Path('/workspaces/kprog-raw/xhelparg7/inline/gen/x86_kvm_corpus_20261201_143829_608812-post-q5UtGl')
ins,_,_,_=ts.gen.parse_native_linked_program('trusted_x86',p)
copies=x86_scalar_copy_loops(ins,isa=ts.gen)
facts=x86_component_remainders(ins,copies,isa=ts.gen);assert len(facts)==1,facts
sub=next(iter(facts));fact=facts[sub];window=copies[fact['copy']][0]
bound_exit=ts.gen.branch_target(window[1].operands[0]);n=next(n for n,i in enumerate(ins) if i.addr==bound_exit)
changed=list(ins);changed[n]=ts.gen.replace(changed[n],mnemonic='mov',operands=('r15d','0x0'))
assert not x86_component_remainders(changed,copies,isa=ts.gen)
changed=list(ins);changed[0]=ts.gen.replace(changed[0],mnemonic='jmp',operands=(hex(sub),))
assert not x86_component_remainders(changed,copies,isa=ts.gen)
changed=dict(copies);c=list(changed[fact['copy']]);c[-2]='X86_R15';changed[fact['copy']]=tuple(c)
assert not x86_component_remainders(ins,changed,isa=ts.gen)
rng=random.Random(719);M=(1<<32)-1
values=[0,1,2,4094,4095,16383,16384,0x7fffffff,0x80000000,0xfffffffe,0xffffffff]
cases=0
for _ in range(20000):
 left,requested,right=(rng.randrange(1<<32) for _ in range(3))
 assert (((left-requested)&M)+((requested-right)&M))&M == (left-right)&M
 cases+=1
for left in values:
 for requested in values:
  for right in values:
   assert (((left-requested)&M)+((requested-right)&M))&M == (left-right)&M
   cases+=1
out={'modular_identity_cases':cases,'invalid_capture_paths':'excluded','intervening_register_write':'excluded','aliased_save_register':'excluded','q5UtGl':facts}
Path('/workspaces/kprog-raw/xhelparg10/remainder-check.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
