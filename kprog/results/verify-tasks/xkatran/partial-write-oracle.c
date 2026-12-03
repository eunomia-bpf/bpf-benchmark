#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define X86_SIM_ENABLE_STACK 1
#define X86_SIM_USE_STATE_STRUCT 1
#include "kprog/x86/x86_sim_local_bpf.h"
unsigned long native_lab_entry_input(unsigned int kind) { (void)kind; abort(); }
int main(void) {
    struct x86_sim_state state, expected;
    struct x86_sim_state *__x86_state=&state;
    uint64_t seed=0x34fc91e38a72bd65ULL;
    unsigned long cases=0;
    X86_SIM_L_DECLARE_STACK_VALUES();
    for (unsigned reg=0;reg<16;reg++) if (reg!=X86_RSP)
    for (unsigned tag=0;tag<=12;tag++)
    for (unsigned mode=0;mode<3;mode++)
    for (unsigned n=0;n<1024;n++) {
        seed^=seed<<13; seed^=seed>>7; seed^=seed<<17;
        uint64_t old=seed;
        seed^=seed<<13; seed^=seed>>7; seed^=seed<<17;
        uint64_t value=seed;
        unsigned width=mode==2?2:1, shift=mode==1?8:0;
        memset(&state,0x5a,sizeof(state));
        state.native_stack_base=0xfedcba9876543000ULL;
        state.rsp.ptr=(void *)(intptr_t)-16;
        state.gpr_cells[reg].value.ptr=(void *)(uintptr_t)old;
        state.gpr_cells[reg].tag=tag;
        memcpy(&expected,&state,sizeof(state));
        uint64_t bits=old+(tag==X86_SIM_TAG_STACK?state.native_stack_base:0);
        uint64_t lane_mask=width==1?255:65535;
        uint64_t result=(bits&~(lane_mask<<shift))|((value&lane_mask)<<shift);
        expected.gpr_cells[reg].value.ptr=(void *)(uintptr_t)result;
        expected.gpr_cells[reg].tag=X86_SIM_TAG_SCALAR;
        X86_SIM_L_WRITE_REG_WIDTH_SHIFT(reg,value,width,shift);
        if (memcmp(&state,&expected,sizeof(state))) {
            fprintf(stderr,"partial write mismatch reg=%u tag=%u width=%u shift=%u case=%u\n",reg,tag,width,shift,n);
            return 1;
        }
        cases++;
    }
    printf("partial-register writes: %lu whole-state cases passed\n",cases);
    return 0;
}
