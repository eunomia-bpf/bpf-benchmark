#include <stdio.h>
#define X86_SIM_ENABLE_STACK 1
#define X86_SIM_STACK_BYTES 256U
#define X86_SIM_STACK_VALUE_WORDS(M) M(1) M(3)
#define X86_SIM_STACK_VALUE_CELLS(M) M(0)
#define __x86_stack_value_ptr_1 __x86_stack_value_cell_0
#define __x86_stack_value_ptr_3 __x86_stack_value_cell_0
#include "kprog/x86/x86_sim_local_bpf.h"
unsigned long native_lab_entry_input(unsigned int kind) { return 0; }
int main(void) {
    static char target;
    X86_SIM_ENTRY_RAW((void *)0);
    __x86_rsp.ptr=(void *)-256L;
    X86_SIM_L_STACK_VALUES_SAVE(8U,X86_WIDTH_64,&target,X86_SIM_TAG_MAP_VALUE);
    X86_SIM_L_STACK_VALUES_SAVE(24U,X86_WIDTH_64,&target,X86_SIM_TAG_CODE);
    X86_SIM_L_EXEC_STORE(X86_OP_MOV_STORE_IMM,X86_RSP,0,X86_WIDTH_8,
        X86_MEM_AUX(X86_REG_NONE,0)|X86_SIM_L_DEAD_NARROW_SAVE,(8ULL<<32)|42U);
    struct x86_sim_stack_value erased=X86_SIM_L_STACK_VALUES_READ(8U,X86_WIDTH_64);
    struct x86_sim_stack_value live=X86_SIM_L_STACK_VALUES_READ(24U,X86_WIDTH_64);
    if (X86_SIM_L_STACK_READ(-248L,X86_WIDTH_8)!=42 || erased.tag!=X86_SIM_TAG_SCALAR ||
        live.tag!=X86_SIM_TAG_CODE || live.pointer!=&target) return 1;
    puts("dead auxiliary save retains raw byte, erasure, and aliased live representative");
    return 0;
}
