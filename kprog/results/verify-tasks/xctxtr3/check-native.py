import sys,time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as g
p=Path('/workspaces/kprog-raw/xctxtr2/gen/x86_kvm_corpus_20261201_143829_608812-post-4ZLWnI')
i,f,e,r=g.parse_native_linked_program('trusted_x86',p)
text=g.render_program('trusted_x86',i,f,kind='raw',exit_addr=e,rodata16=r,program_section='kprobe/trusted')
Path('/workspaces/kprog-raw/xctxtr3/context-render.txt').write_text('\n'.join(l for l in text.splitlines() if 'X86_SIM_L_CTX_FIXED_LOAD(ctx,' in l))
print('instructions',len(i),'fixed reads',text.count('X86_SIM_L_CTX_FIXED_LOAD(ctx,'))
print('context+80',text.count('X86_SIM_L_CTX_FIXED_LOAD(ctx, 80,'))
