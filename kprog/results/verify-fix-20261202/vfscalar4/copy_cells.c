/* Detect copy/fill epilogues discarding facts outside their write interval. */
#define X86_SIM_USE_STATE_STRUCT
#define X86_SIM_ENABLE_STACK 1
#include "x86_sim_local_bpf.h"
#include "../formal/oracles/x86_no_helpers_host.h"
#include <stdio.h>
#include <string.h>
#undef X86_SIM_L_UNSPECIFIED
#define X86_SIM_L_UNSPECIFIED() 0ULL

static int check(unsigned copy, unsigned stack, unsigned reg)
{
    struct x86_sim_state s={0};
    X86_SIM_L_BIND_COMMON_STATE(&s);
    unsigned char source=0x5a, target=0;
    unsigned long marker=123;
    void *destination=stack ? &s.stack_mem.b[24] : &target;
    s.rsp.ptr=(void *)-64L;
    s.rdi.ptr=destination;
    s.rdi_tag=stack ? X86_SIM_TAG_STACK : X86_SIM_TAG_MAP_VALUE;
    s.rsi.ptr=copy ? &source : (void *)0x5a;
    s.rsi_tag=copy ? X86_SIM_TAG_MAP_VALUE : X86_SIM_TAG_SCALAR;
    s.rdx.ptr=(void *)1;
    X86_SIM_L_STACK_VALUES_SAVE(0,X86_WIDTH_64,&marker,X86_SIM_TAG_ABI);
    X86_SIM_L_STACK_VALUES_SAVE(24,X86_WIDTH_64,&marker,X86_SIM_TAG_MAP_VALUE);
    if (copy) {
        if (reg) X86_SIM_L_EXEC_CALL_MEMCPY_REG(0);
        else X86_SIM_L_EXEC_CALL_MEMCPY(1);
    } else {
        if (reg) X86_SIM_L_EXEC_CALL_MEMSET_REG(0);
        else X86_SIM_L_EXEC_CALL_MEMSET(1);
    }
    struct x86_sim_stack_value outside=X86_SIM_L_STACK_VALUES_READ(0,X86_WIDTH_64);
    struct x86_sim_stack_value touched=X86_SIM_L_STACK_VALUES_READ(24,X86_WIDTH_64);
    return outside.tag==X86_SIM_TAG_ABI && outside.pointer==&marker &&
        touched.tag==(stack ? X86_SIM_TAG_SCALAR : X86_SIM_TAG_MAP_VALUE) &&
        *(unsigned char *)destination==0x5a && s.rax.ptr==destination;
}
int main(void)
{
    unsigned passed=0;
    for (unsigned copy=0;copy<2;copy++)
        for (unsigned stack=0;stack<2;stack++)
            for (unsigned reg=0;reg<2;reg++) passed+=check(copy,stack,reg);
    printf("copy/fill cell cases: %u/8\n",passed);
    return passed!=8;
}
