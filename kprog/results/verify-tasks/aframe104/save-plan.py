r=__import__('pathlib').Path('/workspaces/kprog-raw/aframe104')
import sys,importlib.util,subprocess,json
from pathlib import Path
r=Path('/var/tmp/kprog-worktrees/kprog-aframe104');sys.path[:0]=[str(r/'kprog/arm64/micro-prog'),str(r/'kprog')]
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

json.dump({'iterator_forms':[x for x in plan if isinstance(x,str) and 'bpf_for(' in x], 'hot_copy':[(hex(ins[x[1]].addr),x[2]) for x in plan if isinstance(x,tuple) and 0x327c<=ins[x[1]].addr<=0x3298]},open('/workspaces/kprog-raw/aframe104/plan-summary.json','w'),indent=2)