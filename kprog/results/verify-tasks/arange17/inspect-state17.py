from pathlib import Path
import sys,subprocess,importlib.util
w=Path('/var/tmp/kprog-worktrees/kprog-arange17');sys.path[:0]=[str(w/'kprog'),str(w/'kprog/arm64/micro-prog')]
p=w/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py';spec=importlib.util.spec_from_file_location('g15',p);g=importlib.util.module_from_spec(spec);sys.modules['g15']=g;spec.loader.exec_module(g)
b=Path('/workspaces/kprog-raw/arange14/gen18/arm64_qemu_corpus_19700101_000002_713901-post-DtnFwf/trusted_arm64.proof.o')
insns=g.parse_flat_instructions(subprocess.check_output(['aarch64-linux-gnu-objdump','-dr',str(b)],text=True));states={};g.collect_layout(insns,{},g,source_states=states)
for pc in [0xe5c,0x2f4c]:
 s=states[((),pc)]; print(hex(pc), 'x2 constant',s.constants[2], 'maximum',s.maxima[2], 'x0 alias',repr(s.aliases[0]))
