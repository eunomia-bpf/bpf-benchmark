from pathlib import Path
import runpy
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar10/push-edit.py')
p=Path('kprog/x86/x86_sim_local_bpf.h')
s=p.read_text()
old='volatile __u64 __x86_stack_value_tagw[X86_SIM_L_SV_TAGWORDS]={0};'
assert s.count(old)==1
p.write_text(s.replace(old, '__u64 __x86_stack_value_tagw[X86_SIM_L_SV_TAGWORDS]={0};'))
