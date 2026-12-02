from pathlib import Path
import runpy
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar10/push-edit.py')
p=Path('kprog/x86/x86_sim_local_bpf.h');s=p.read_text()
old='#define X86_SIM_L_SV_DECLARE(I) void *volatile X86_SIM_L_SV_PTR(I)=0;'
new='#define X86_SIM_L_SV_DECLARE(I) void *X86_SIM_L_SV_PTR(I)=0;'
assert s.count(old)==1
p.write_text(s.replace(old,new))
