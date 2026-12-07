import importlib.util,sys,json,bisect,re
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper195');R=Path('/workspaces/kprog-raw/copyhelper195')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('render_isa',W/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
D=Path('/workspaces/kprog-raw/copyhelper182/gen/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp')
insns,functions,end,rodata=g.parse_native_linked_program('trusted_x86',D)
a=json.loads((D/'artifacts.json').read_text())

def record(insns, states, memory, **kwargs):
 regs=list(dict.fromkeys(r[0] for r in g.REGS.values()));pcs={0x1309,0x1311,0x1316,0x131c,0x131f,0x1327,0x15b8,0x15bb,0x15be,0x15c3,0x15c8}
 out={}
 for (_,pc),st in states.items():
  if pc not in pcs:continue
  out.setdefault(hex(pc),[]).append(dict(aliases={r:str(st.aliases[i]) for i,r in enumerate(regs)},constants={r:str(st.constants[i]) for i,r in enumerate(regs)},tags={r:st.tags[i] for i,r in enumerate(regs)}))
 (R/'source-contexts.json').write_text(json.dumps(out,indent=2)+'\n')
 raise RuntimeError('contexts-recorded')
g.x86_bounded_pair_reloads=record
try:
 g.render_program('trusted_x86',insns,functions,kind='raw',exit_addr=end,rodata16=rodata,program_section='kprobe/trusted',trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in a['maps']],kernel_functions={})
except RuntimeError as e:
 if str(e)!='contexts-recorded':raise
print('source contexts recorded')
