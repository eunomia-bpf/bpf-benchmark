r=__import__('pathlib').Path('/workspaces/kprog-raw/aframe104')
import sys,importlib.util,subprocess,json
from pathlib import Path
r=Path('/var/tmp/kprog-worktrees/kprog-aframe113');sys.path[:0]=[str(r/'kprog/arm64/micro-prog'),str(r/'kprog')]
p=r/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py'
spec=importlib.util.spec_from_file_location('aframe95_isa',p);isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
b='/workspaces/kprog-raw/aframe93/tail/gen-slot/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.proof.o'
s=subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',b],text=True);ins=isa.parse_flat_instructions(s)
from verifier_shaping import arm64_counted_region_plan



incoming=set();pred={}
for i in ins:
 if i.mnemonic in {'b','bl','cbz','cbnz','tbz','tbnz'} or i.mnemonic.startswith('b.'):
  if not i.reloc_symbol:
   t=isa.branch_target(i.operands[-1]);incoming.add(t);pred.setdefault(t,set()).add(i.addr)
plan=arm64_counted_region_plan(ins,isa=isa,incoming=incoming,predecessors=pred)


from collections import Counter
actual=[x if isinstance(x,int) else x[1] for x in plan if isinstance(x,(int,tuple))]
# Each branch representation retains both compilation arms. Compare arms separately.
print('native_instructions',len(ins),'iterator_forms',sum(isinstance(x,str) and 'bpf_for(' in x for x in plan))
