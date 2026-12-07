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
   X86_SIM_L_STACK_VALUES_ERASE(12,1);
   assert(X86_SIM_L_STACK_VALUES_READ(8,4).tag==X86_SIM_TAG_SPILLED_U32);
   X86_SIM_L_STACK_VALUES_SAVE_IMM(12,1,1);
   assert(X86_SIM_L_STACK_VALUES_READ(8,4).tag==X86_SIM_TAG_SPILLED_U32);
   X86_SIM_L_STACK_VALUES_ERASE_BYTES(12,4);
   assert(X86_SIM_L_STACK_VALUES_READ(8,4).tag==X86_SIM_TAG_SPILLED_U32);
   X86_SIM_L_STACK_VALUES_ERASE_BYTES(11,1);
   assert(X86_SIM_L_STACK_VALUES_READ(8,4).tag==0);
   cases++;
 }
 printf("%u dynamic uint32 values: native bytes, width matching, disjoint and overlapping output intervals passed\n",cases);
 unsigned matrix_cases=0;
 for (unsigned mode=0;mode<5;mode++) {
   unsigned width=mode<4 ? 1U<<mode : 8U;
   for (unsigned start=0;start<32;start++) for (unsigned len=0;len<=32;len++) {
     X86_SIM_L_STACK_VALUES_CLEAR();
     if (mode<3) X86_SIM_L_STACK_VALUES_SAVE_IMM(8,width,0x12345678);
     else X86_SIM_L_STACK_VALUES_SAVE(8,8,(void *)(long)0x12345678,mode==4 ? 6 : 0);
     struct x86_sim_stack_value before=X86_SIM_L_STACK_VALUES_READ(8,width);
     X86_SIM_L_STACK_VALUES_ERASE_BYTES(start,len);
     struct x86_sim_stack_value after=X86_SIM_L_STACK_VALUES_READ(8,width);
     int overlaps=len && start<8+width && start+len>8;
     assert(after.tag==(overlaps ? 0 : before.tag));
     if (!overlaps) assert(after.pointer==before.pointer);
     matrix_cases++;
   }
 }
 printf("%u cache interval cases: widths 1/2/4/8, scalar and pointer, zero/disjoint/overlap passed\n",matrix_cases);
 return 0;
}
