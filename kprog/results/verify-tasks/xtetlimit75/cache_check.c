#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64; typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_BYTES 16U
#define KPROG_X86_STACK_WORDS(N) (((N)+7U)/8U)
#define X86_SIM_STACK_VALUE_WORDS(M) M(0) M(1)
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_TAG_STACK 4U
#define X86_WIDTH_8 1U
#define X86_WIDTH_16 2U
#define X86_WIDTH_32 4U
#define X86_WIDTH_64 8U
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (-16LL)
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit75/kprog/verifier_range_shaping.h"
int main(void) {
 unsigned cases=0; __u64 olds[]={0,~0ULL,0x100000001ULL,0x87654321abcdef01ULL};
 for(unsigned width=1;width<=4;width*=2) for(unsigned o=0;o<4;o++) for(unsigned v=0;v<256;v++) {
  X86_SIM_L_DECLARE_STACK_VALUES();
  __u64 mask=~0ULL>>(64-width*8), raw=(olds[o]&~mask)|(v&mask);
  X86_SIM_L_STACK_VALUES_SAVE(0,8,(void *)(uintptr_t)olds[o],X86_SIM_TAG_SCALAR);
  X86_SIM_L_STACK_VALUES_ERASE(0,width);
  X86_SIM_L_STACK_VALUES_SAVE_IMM(0,width,v);
  assert(X86_SIM_L_SV_TAG_GET(0)==X86_SIM_L_SPILLED_NARROW_TAG(width));
  for(unsigned read=1;read<=8;read*=2) {
   struct x86_sim_stack_value saved=X86_SIM_L_STACK_VALUES_READ(0,read);
   __u64 got=saved.tag==X86_SIM_L_SPILLED_NARROW_TAG(read) && saved.tag!=0 ? (uintptr_t)saved.pointer : raw;
   __u64 readmask=~0ULL>>(64-read*8);
   assert((got&readmask)==(raw&readmask)); cases++;
  }
 }
 printf("%u actual cache-macro read cases passed\n",cases);
 return 0;
}
