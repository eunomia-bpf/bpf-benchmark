import json,sys
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xhelparg10');sys.path.insert(0,str(w/'kprog/x86'))
import trusted_specializer as ts
from verifier_shaping import x86_scalar_copy_loops
p=Path('/workspaces/kprog-raw/xhelparg7/inline/gen/x86_kvm_corpus_20261201_143829_608812-post-q5UtGl')
ins,_,_,_=ts.gen.parse_native_linked_program('trusted_x86',p)
copies=x86_scalar_copy_loops(ins,isa=ts.gen);assert len(copies)>=1
pc=next(pc for pc,c in copies.items() if not isinstance(c[1],int));window=copies[pc][0];index=next(n for n,i in enumerate(ins) if i.addr==pc)
cases={}
mutations={
 'nonzero_counter_entry':(index-1,dict(mnemonic='mov',operands=(ins[index-1].operands[0],'0x1'))),
 'wrong_backedge_condition':(index+len(window)-1,dict(mnemonic='je')),
 'wide_read':(index+3,dict(operands=(window[3].operands[0],window[3].operands[1].replace('BYTE PTR','WORD PTR')))),
 'external_entry_inside_loop':(0,dict(mnemonic='jmp',operands=(hex(window[2].addr),))),
}
for name,(n,change) in mutations.items():
 candidate=list(ins);candidate[n]=ts.gen.replace(candidate[n],**change)
 after=x86_scalar_copy_loops(candidate,isa=ts.gen)
 assert pc not in after,(name,after)
 cases[name]='preserved original representation'
Path('/workspaces/kprog-raw/xhelparg10/recognizer17-check.json').write_text(json.dumps(cases,indent=2)+'\n')
print(json.dumps(cases))
