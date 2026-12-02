"""Retain relative stack offsets and keep address formation in its type arm."""
from pathlib import Path
import runpy
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar14/offset-edit.py')
p=Path('kprog/x86/x86_sim_local_bpf.h')
s=p.read_text()
old='           __x86_materialized=X86_SIM_L_STACK_PTR(__x86_offset);'
new='           __x86_materialized=X86_SIM_L_STACK_MATERIALIZE(__x86_offset);'
assert s.count(old)==1
s=s.replace(old,new)
pos=s.index('#define X86_SIM_L_READ_REG_PTR(REG)')
addition=r'''/* Form the private-arena address only in the STACK type arm. The assembly
 * is the same 64-bit addition as the C expression, with its control dependence. */
#if defined(__bpf__) || defined(__BPF__)
#define X86_SIM_L_STACK_MATERIALIZE(OFFSET) \
    ({ void *__x86_arena_top=X86_SIM_L_STACK_PTR(0); \
       asm volatile("%0 += %1" : "+r"(__x86_arena_top) : "r"((__s64)(OFFSET))); \
       __x86_arena_top; })
#else
#define X86_SIM_L_STACK_MATERIALIZE(OFFSET) X86_SIM_L_STACK_PTR(OFFSET)
#endif

'''
p.write_text(s[:pos]+addition+s[pos:])
