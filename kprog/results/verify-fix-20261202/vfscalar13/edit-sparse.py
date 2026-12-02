from pathlib import Path
import runpy
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar10/push-edit.py')
p=Path('kprog/x86/x86_sim_local_bpf.h');s=p.read_text()
old='#define X86_SIM_L_SV_DECLARE(I) void *volatile X86_SIM_L_SV_PTR(I)=0;'
new='#define X86_SIM_L_SV_DECLARE(I) void *X86_SIM_L_SV_PTR(I);'
assert s.count(old)==1;s=s.replace(old,new)
old='X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SCALAR); X86_SIM_L_SV_PTR(I)=0;'
new='X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SCALAR);'
assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s)
