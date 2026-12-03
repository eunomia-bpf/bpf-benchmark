import sys,json
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xhelparg10');sys.path.insert(0,str(w/'kprog/x86'))
import trusted_specializer as ts
from verifier_shaping import x86_scalar_copy_loops,append_x86_scalar_copy
p=Path('/workspaces/kprog-raw/xhelparg8/round17/gen/x86_kvm_corpus_20261201_143829_608812-post-GGEWu5')
ins,_,_,_=ts.gen.parse_native_linked_program('trusted_x86',p);copies=x86_scalar_copy_loops(ins,isa=ts.gen);fixed={pc:c for pc,c in copies.items() if isinstance(c[1],int)};assert len(fixed)==4,fixed
out=[]
for pc,c in fixed.items():
 n=next(n for n,i in enumerate(ins) if i.addr==pc)
 for value in ('-0x1','0x1000'):
  candidate=list(ins);candidate[n]=ts.gen.replace(candidate[n],operands=(candidate[n].operands[0],value));assert pc not in x86_scalar_copy_loops(candidate,isa=ts.gen)
 candidate=list(ins);candidate[n-1]=ts.gen.replace(candidate[n-1],mnemonic='mov',operands=(candidate[n-1].operands[0],'0x1'));assert pc not in x86_scalar_copy_loops(candidate,isa=ts.gen)
 lines=[];append_x86_scalar_copy(lines,c,isa=ts.gen)
 assert not any("WRITE_REG_WIDTH(None" in l for l in lines),lines
 assert any('SET_SUB_FLAGS(__x86_count, 4095ULL, __x86_count - 4095ULL' in l for l in lines)
 out.append(dict(pc=hex(pc),bound=c[1],nonzero_entry='preserved',negative_bound='preserved',wide_bound='preserved',comparison_operand_order='counter then native bound'))
Path('/workspaces/kprog-raw/xhelparg10/constant19-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
