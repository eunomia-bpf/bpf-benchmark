from pathlib import Path
import runpy
p=Path('kprog/x86/x86_sim_local_bpf.h')
if 'struct x86_sim_stack_value __x86_pp_saved=' not in p.read_text():
    runpy.run_path('kprog/results/verify-fix-20261202/vfscalar10/push-edit.py')
s=p.read_text()
old='#define X86_SIM_L_SV_DECLARE(I) void *volatile X86_SIM_L_SV_PTR(I)=0;'
new='#define X86_SIM_L_SV_DECLARE(I) void *X86_SIM_L_SV_PTR(I)=0;'
assert s.count(old)==1
p.write_text(s.replace(old,new))
p=Path('kprog/x86/x86_sim_inline.h')
s=p.read_text()
old='struct x86_sim_inline_value { void *volatile *pointer; };'
new='struct x86_sim_inline_value { void **pointer; };'
assert s.count(old)==1
p.write_text(s.replace(old,new))
