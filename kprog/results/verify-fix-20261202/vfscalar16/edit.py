from pathlib import Path
import runpy
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar15/edit.py')
p=Path('kprog/x86/x86_sim_local_bpf.h'); s=p.read_text()
a='void *__x86_hw_dst=X86_SIM_L_HELPER_ARG_PTR(DST);'
b='__s64 __x86_hw_offset=(__s64)(long)X86_SIM_L_REG_VALUE(DST);'
assert s.count(a)==1; s=s.replace(a,b)
a='(__u64)(long)__x86_hw_dst-(__u64)(long)&__x86_stack_mem.b[0]'
b='X86_SIM_L_STACK_INDEX(__x86_hw_offset)'
assert s.count(a)==1; s=s.replace(a,b)
p.write_text(s)
