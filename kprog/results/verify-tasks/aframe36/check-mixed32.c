#define ARM64_SIM_ENABLE_STACK 1
#define ARM64_SIM_STACK_BYTES 32U
#define ARM64_SIM_STACK_BIAS 32LL
#define ARM64_SIM_STACK_POINTER_TYPE(I) __typeof__(__builtin_choose_expr((I)==0, (__u32)0, *(volatile __u64 *)0))
#define ARM64_SIM_STACK_POINTER_WORDS(M) M(0) M(1) M(2) M(3)
#include "/var/tmp/kprog-worktrees/kprog-aframe35/kprog/arm64/arm64_sim_local_bpf.h"
#define __bpf__ 1
#undef KPROG_ARM64_RANGE_SHAPING_H
#include "/var/tmp/kprog-worktrees/kprog-aframe35/kprog/verifier_range_shaping.h"
#include <assert.h>
int main(void) {
 ARM64_SIM_L_DECLARE_STACK();
 __u64 __a64_numeric_sp=0, __a64_numeric_return=0, state=33; int __a64_numeric_sp_valid=1, __a64_numeric_return_valid=1;
 __a64_sp=-32; unsigned char expected[32]={0};
 for (unsigned n=0;n<1000;n++) {
  state^=state<<13;state^=state>>7;state^=state<<17;
  unsigned word=(state>>8)%4, width=1U<<((state>>6)%4), index=word*8; __u64 value=state;
  switch(word) {
   case 0: ARM64_SIM_L_STACK_WRITE_OWNED(-32,width,value,ARM64_SIM_TAG_SCALAR); break;
   case 1: ARM64_SIM_L_STACK_WRITE_OWNED(-24,width,value,ARM64_SIM_TAG_SCALAR); break;
   case 2: ARM64_SIM_L_STACK_WRITE_OWNED(-16,width,value,ARM64_SIM_TAG_SCALAR); break;
   case 3: ARM64_SIM_L_STACK_WRITE_OWNED(-8,width,value,ARM64_SIM_TAG_SCALAR); break;
  }
  for(unsigned i=0;i<width;i++) expected[index+i]=(value>>(i*8))&255;
  for(unsigned at=0;at<32;at++) for(unsigned w=1;w<=8 && at+w<=32;w*=2) {
   if (at==0 && w==8) continue; /* Cell zero is observed only as low-word. */
   __u64 actual,want=0;for(unsigned i=0;i<w;i++) want|=(__u64)expected[at+i]<<(i*8);
   ARM64_SIM_L_STACK_READ_OWNED_INTO(actual,at-32LL,w); assert(actual==want);
  }
  if(n%11==0) ARM64_SIM_L_SCALAR_STACK_INVALIDATE();
 }
 return 0;
}
