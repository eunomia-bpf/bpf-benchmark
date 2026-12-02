from pathlib import Path
import subprocess

# Restore the immediate-width stack facts already characterized by vfsleep.
for name in ('header', 'abi'):
    subprocess.run(['patch', '--batch', '--forward', '-p1', '-i',
                    'kprog/results/verify-fix-20261202/vfsleep/narrow-ghost-' + name + '.patch'], check=True)

p = Path('kprog/x86/x86_sim_local_bpf.h')
s = p.read_text()
def replace(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)

# Registers and saved STACK cells hold relative offsets. Materialization is
# confined to pointer consumers; numeric consumers add the native entry SP.
replace('#define X86_SIM_L_READ_REG_PTR(REG)                                         \\\n\tX86_SIM_L_REG_VALUE(REG)',
        '#define X86_SIM_L_READ_REG_PTR(REG) \\\n    ((REG)!=X86_RSP && X86_SIM_L_REG_TAG(REG)==X86_SIM_TAG_STACK ? \\\n        X86_SIM_L_STACK_PTR((__s64)(long)X86_SIM_L_REG_VALUE(REG)) : X86_SIM_L_REG_VALUE(REG))')
replace('void *__x86_rd_ptr = X86_SIM_L_READ_REG_PTR(__x86_rd_reg);',
        'void *__x86_rd_ptr = X86_SIM_L_REG_VALUE(__x86_rd_reg);')
replace('X86_SIM_L_STACK_NUMERIC_BITS_INTO(__x86_rd_value, __x86_rd_ptr);',
        '__x86_rd_value += __x86_native_stack_base;')
anchor='\t\t__u8 __x86_wr_next_tag = (TAG);                           \\\n'
replace(anchor, anchor + '        if ((REG)!=X86_RSP && __x86_wr_next_tag==X86_SIM_TAG_STACK) \\\n            __x86_wr_next_ptr=(void *)(long)((__u64)(long)__x86_wr_next_ptr-(__u64)(long)X86_SIM_L_STACK_PTR(0)); \\\n')
replace('X86_SIM_L_STACK_NUMERIC_BITS_INTO(__x86_wr_stack_bits, __x86_wr_cell.ptr);',
        '__x86_wr_stack_bits=(__u64)(long)__x86_wr_cell.ptr+__x86_native_stack_base;', 2)
# SAVE/READ bridge the offset cells to the existing typed-pointer API.
replace('void *__x86_sv_pointer=(POINTER); X86_SIM_L_SV_EACH(X86_SIM_L_SV_SAVE_ONE)',
        'void *__x86_sv_pointer=(POINTER); \\\n             if (__x86_sv_tag==X86_SIM_TAG_STACK) \\\n                 __x86_sv_pointer=(void *)(long)((__u64)(long)__x86_sv_pointer-(__u64)(long)X86_SIM_L_STACK_PTR(0)); \\\n             X86_SIM_L_SV_EACH(X86_SIM_L_SV_SAVE_ONE)')
replace('__x86_sv_result.pointer=X86_SIM_L_SV_PTR(I);',
        '__x86_sv_result.pointer=X86_SIM_L_SV_TAG_GET(I)==X86_SIM_TAG_STACK ? \\\n             X86_SIM_L_STACK_PTR((__s64)(long)X86_SIM_L_SV_PTR(I)) : X86_SIM_L_SV_PTR(I);')
p.write_text(s)
