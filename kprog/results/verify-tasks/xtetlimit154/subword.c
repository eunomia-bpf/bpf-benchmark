#include <stdint.h>
#include <assert.h>
#include <string.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint8_t __u8;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_BYTES 32
#define KPROG_X86_STACK_WORDS(N) ((N)/8)
#define X86_SIM_STACK_VALUE_WORDS(M) M(0) M(1) M(2) M(3)
#define X86_SIM_TAG_SCALAR 0
#define X86_WIDTH_8 1
#define X86_WIDTH_16 2
#define X86_WIDTH_32 4
#define X86_WIDTH_64 8
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (-32)
#define X86_SIM_L_MEMORY_TAG(T) ((T)>0 && (T)<9)
#include "kprog/verifier_range_shaping.h"
int main(void) {
 X86_SIM_L_DECLARE_STACK_VALUES();
 unsigned char bytes[32]={0};
 unsigned cases=0;
 for (uint64_t n=0;n<=4096;n++) {
   uint64_t input=(1ULL<<40)|n;
   uint32_t native=(uint32_t)input;
   X86_SIM_L_STACK_VALUES_ERASE(8,4);
   memcpy(bytes+8,&native,4);
   X86_SIM_L_STACK_VALUES_SAVE_IMM(8,4,input);
   struct x86_sim_stack_value v=X86_SIM_L_STACK_VALUES_READ(8,4);
   assert(v.tag==X86_SIM_TAG_SPILLED_U32 && (uint64_t)(long)v.pointer==native);
   assert(X86_SIM_L_STACK_VALUES_READ(8,8).tag==0);
   assert(X86_SIM_L_STACK_VALUES_READ(8,2).tag==0);
   X86_SIM_L_STACK_VALUES_ERASE_BYTES(0,8);
   assert(X86_SIM_L_STACK_VALUES_READ(8,4).tag==X86_SIM_TAG_SPILLED_U32);
   X86_SIM_L_STACK_VALUES_ERASE_BYTES(8,0);
   assert(X86_SIM_L_STACK_VALUES_READ(8,4).tag==X86_SIM_TAG_SPILLED_U32);
   X86_SIM_L_STACK_VALUES_ERASE_BYTES(11,1);
   assert(X86_SIM_L_STACK_VALUES_READ(8,4).tag==0);
   cases++;
 }
 printf("%u dynamic uint32 values: native bytes, width matching, disjoint and overlapping output intervals passed\n",cases);
 return 0;
}
