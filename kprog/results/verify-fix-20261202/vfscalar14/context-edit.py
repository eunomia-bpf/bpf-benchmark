from pathlib import Path
import runpy
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar14/offset-edit.py')
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar10/push-edit.py')
runpy.run_path('kprog/results/verify-fix-20261202/vfscalar11/sign-edit.py')
p=Path('kprog/x86/x86_sim_local_bpf.h');s=p.read_text()
a=s.index('#define X86_SIM_L_EXEC_PUSH_POP_STEP(');b=s.index('#define X86_SIM_L_EXEC_PUSH(',a)
body=s[a:b].replace('(SRC)==X86_RSP ? X86_SIM_L_STACK_PTR((__s64)(__x86_l_pp_value-__x86_native_stack_base)) : X86_SIM_L_READ_REG_PTR(SRC)',
                        '(SRC)==X86_RSP ? (void *)(long)(__x86_l_pp_value-__x86_native_stack_base) : X86_SIM_L_REG_VALUE(SRC)')
p.write_text(s[:a]+body+s[b:])
