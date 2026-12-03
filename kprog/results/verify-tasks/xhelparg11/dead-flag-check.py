import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xhelparg10/kprog/x86')
import trusted_specializer as ts
from verifier_shaping import x86_scalar_copy_loops,x86_dead_copy_flags
p=Path('/workspaces/kprog-raw/xhelparg7/inline/gen/x86_kvm_corpus_20261201_143829_608812-post-q5UtGl')
ins,_,_,_=ts.gen.parse_native_linked_program('trusted_x86',p)
copies=x86_scalar_copy_loops(ins,isa=ts.gen);pc=next(iter(copies));copy=copies[pc]
assert x86_dead_copy_flags(ins,copies,isa=ts.gen)[pc]==(True,True)
n=next(n for n,i in enumerate(ins) if i.addr==copy[-1]);changed=list(ins)
changed[n+1]=ts.gen.replace(changed[n+1],mnemonic='inc',operands=(changed[n+1].operands[0],))
assert x86_dead_copy_flags(changed,copies,isa=ts.gen)[pc]==(False,True)
changed=list(ins);changed[n]=ts.gen.replace(changed[n],mnemonic='jne',operands=(hex(copy[-1]),))
assert x86_dead_copy_flags(changed,copies,isa=ts.gen)[pc]==(False,True)
changed=list(ins);changed[n+1]=ts.gen.replace(changed[n+1],operands=(changed[n+1].operands[0],'DWORD PTR [r15]'))
assert x86_dead_copy_flags(changed,copies,isa=ts.gen)[pc]==(False,True)
result={'positive_native_exits':2,'partial_flag_write':'keeps flags','conditional_flag_reader':'keeps flags','faulting_flag_write_operand':'keeps flags'}
Path('/workspaces/kprog-raw/xhelparg10/dead-flag-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
