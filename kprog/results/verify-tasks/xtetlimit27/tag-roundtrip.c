#include <stdint.h>
#include <stdio.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64; typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_STACK_BYTES 64U
#define KPROG_X86_STACK_WORDS(N) ((N)/8U)
#define X86_SIM_STACK_VALUE_WORDS(OP) OP(0) OP(1) OP(2) OP(3) OP(4) OP(5) OP(6) OP(7)
#define X86_WIDTH_8 1U
#define X86_WIDTH_16 2U
#define X86_WIDTH_32 4U
#define X86_WIDTH_64 8U
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (-64LL)
#include "kprog/verifier_range_shaping.h"
int main(void) {
 X86_SIM_L_DECLARE_STACK_VALUES();
 unsigned tags[]={0,1,2,3,4,5,6,7,8,X86_SIM_TAG_SPILLED_SCALAR,X86_SIM_TAG_SPILLED_U8,X86_SIM_TAG_SPILLED_U16,X86_SIM_TAG_SPILLED_U32};
 for(unsigned i=0;i<8;i++) for(unsigned t=0;t<sizeof(tags)/sizeof(tags[0]);t++) {
  X86_SIM_L_SV_TAG_SET(i,tags[t]);
  if(X86_SIM_L_SV_TAG_GET(i)!=tags[t]) {printf("tag round-trip mismatch: %u -> %u\n",tags[t],X86_SIM_L_SV_TAG_GET(i));return 1;}
 }
 X86_SIM_L_STACK_VALUES_CLEAR();
 unsigned widths[]={1,2,4};
 for(unsigned w=0;w<3;w++) {
  X86_SIM_L_STACK_VALUES_SAVE_IMM(0,widths[w],0x12345678ULL);
  struct x86_sim_stack_value saved;
  X86_SIM_L_STACK_VALUES_READ_INTO(saved,0,widths[w]);
  __u64 expected=0x12345678ULL & (~0ULL>>(64-8*widths[w]));
  if(saved.tag!=X86_SIM_L_SPILLED_NARROW_TAG(widths[w]) || (__u64)(long)saved.pointer!=expected)return 2;
  X86_SIM_L_STACK_VALUES_READ_INTO(saved,0,8);
  if(saved.tag!=X86_SIM_TAG_SCALAR)return 3;
  X86_SIM_L_STACK_VALUES_ERASE(0,widths[w]);
  X86_SIM_L_STACK_VALUES_READ_INTO(saved,0,widths[w]);
  if(saved.tag!=X86_SIM_TAG_SCALAR)return 4;
 }
 puts("104 tag round-trips; 3 narrow-width restores, width exclusions and invalidations passed");
 return 0;
}
