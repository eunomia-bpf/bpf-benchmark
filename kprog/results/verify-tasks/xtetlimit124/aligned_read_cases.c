#include "kprog/x86/x86_sim_local_bpf.h"
#include <stdio.h>
#include <assert.h>
#undef X86_SIM_L_STACK_INDEX
#undef X86_SIM_L_STACK_MATERIALIZE
#undef X86_SIM_L_STACK_SP
#undef X86_SIM_L_UNSPECIFIED
#undef X86_SIM_L_EFFECTIVE_WIDTH
#define X86_SIM_L_STACK_INDEX(OFF) ((__u64)((OFF)+512))
#define X86_SIM_L_STACK_MATERIALIZE(OFF) (bytes+X86_SIM_L_STACK_INDEX(OFF))
#define X86_SIM_L_STACK_SP() sp
#define X86_SIM_L_UNSPECIFIED() 0x123456789abcdef0ULL
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
static __u8 bytes[512] __attribute__((aligned(8)));
static __s64 sp;
int main(void) {
 unsigned cases=0;
 for(unsigned seed=0;seed<16;seed++) {
  for(unsigned j=0;j<512;j++) bytes[j]=(__u8)(j*131+seed*17);
  for(__s64 off=-512;off<=-8;off+=8)
   for(sp=-512;sp<=off;sp+=8) {
    assert(X86_SIM_L_STACK_READ_OWNED(off,X86_WIDTH_64)==*(__u64 *)X86_SIM_L_STACK_MATERIALIZE(off));
    cases++;
   }
 }
 printf("aligned owned and direct word reads agree: %u cases\n",cases);
}
