import importlib.util,json,subprocess,sys
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-xpair9');p=w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py'
sys.path.insert(0,str(p.parent));s=importlib.util.spec_from_file_location('trace_isa',p);isa=importlib.util.module_from_spec(s);sys.modules[s.name]=isa;s.loader.exec_module(isa)
obj='/workspaces/kprog-raw/xpair3/candidate-gen/x86_kvm_corpus_20261201_143829_608812-post-8wjan3/trusted_x86.proof.o'
insns=isa.parse_asm_text(subprocess.check_output(['objdump','-dr','-z','--insn-width=16','-Mintel',obj],text=True,stdin=subprocess.DEVNULL));by={i.addr:i for i in insns};prev={i.addr:set() for i in insns}
for i,nxt in zip(insns,insns[1:]):
 edges=[] if i.mnemonic in {'jmp','ret'} else [nxt.addr]
 if i.mnemonic.startswith('j') and isa.has_direct_branch_target(i.operands[0]):edges.append(isa.branch_target(i.operands[0]))
 for edge in edges:
  if edge in prev:prev[edge].add(i.addr)

from verifier_shaping import x86_scalar_facts
f=x86_scalar_facts(insns,isa=isa)
for pc in [0x2185,0x218c,0x218e]: print(hex(pc),f(pc,"X86_RBP"))

from verifier_shaping import x86_word_copy_counter_ranges
print(x86_word_copy_counter_ranges(insns,isa=isa))
