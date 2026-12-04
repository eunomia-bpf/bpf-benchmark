#define X86_SIM_ENABLE_STACK 1
#define X86_SIM_USE_STATE_STRUCT 1
#include "/var/tmp/kprog-worktrees/kprog-xscalarmem3/kprog/x86/x86_sim_local_bpf.h"
#include <assert.h>
#include <stdio.h>
unsigned long native_lab_entry_input(unsigned int kind) { return 0; }
unsigned long native_lab_exclusive_failure_choice(unsigned int site) { return 0; }
int main(void) {
    struct x86_sim_state state={0};
    X86_SIM_L_BIND_COMMON_STATE(&state);
    state.rsp.ptr=(void *)-64L;
    for(unsigned i=0;i<64;++i) state.stack_mem.b[i]=(unsigned char)(i*37+11);
    unsigned cases=0;
    for(unsigned width=1;width<=8;width*=2) {
        for(unsigned index=0;index+width<=64;++index) {
            __u64 expected=0;
            for(unsigned j=0;j<width;++j) expected|=(__u64)state.stack_mem.b[index+j]<<(8*j);
            assert(X86_SIM_L_STACK_READ_OWNED((long)index-64,width)==expected);
            ++cases;
        }
    }
    printf("%u aligned and unaligned stack byte-window cases passed\n",cases);
}
