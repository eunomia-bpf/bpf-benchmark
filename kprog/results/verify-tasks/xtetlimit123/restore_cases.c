#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t __u64;
typedef uint32_t __u32;
typedef uint8_t __u8;
typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_TAG_STACK 4U
#define X86_WIDTH_8 1U
#define X86_WIDTH_16 2U
#define X86_WIDTH_32 4U
#define X86_WIDTH_64 8U
#include "kprog/verifier_range_shaping.h"
#undef X86_SIM_L_SV_TAG_GET
#undef X86_SIM_L_SV_GET
#undef X86_SIM_L_SCALAR_SV_EACH
#undef X86_SIM_L_SV_EACH
#undef X86_SIM_L_SCALAR_WORD_PRESENT
#define X86_SIM_L_SV_TAG_GET(I) tags[I]
#define X86_SIM_L_SV_GET(I,TAG) ((void *)(uintptr_t)values[I])
#define X86_SIM_L_SCALAR_SV_EACH(M) M(0) M(1) M(2)
#define X86_SIM_L_SV_EACH(M) M(0) M(1) M(2)
#define X86_SIM_L_SCALAR_WORD_PRESENT(I) 1
#define X86_SIM_L_EFFECTIVE_WIDTH(WIDTH) (WIDTH)
#define X86_SIM_STACK_BYTES 512U
#define X86_SIM_L_STACK_SP() sp
static __u8 tags[3];
static __u64 values[3];
static __s64 sp;
int main(void) {
 const __u64 inputs[]={0,1,0xffffffffULL,0x100000000ULL,0x8000000000000000ULL,~0ULL,0xfefdfcfbfaf9f8f7ULL};
 unsigned cases=0;
 for (unsigned tag=0;tag<256;tag++)
 for (unsigned k=0;k<sizeof(inputs)/sizeof(*inputs);k++)
 for (sp=-512;sp<=-504;sp++) {
  tags[0]=7;tags[1]=tag;tags[2]=11;
  values[0]=0x1111;values[1]=inputs[k];values[2]=0x2222;
  const __u64 raw=inputs[(k+1)%7];
  struct x86_sim_stack_value saved=X86_SIM_L_STACK_VALUES_READ(8U,X86_WIDTH_64);
  __u64 old_bits=saved.tag ? (__u64)(uintptr_t)saved.pointer : raw;
  __u8 old_tag=saved.tag==X86_SIM_TAG_SPILLED_SCALAR ? X86_SIM_TAG_SCALAR : saved.tag;
  __u8 direct_tag=X86_SIM_L_SV_TAG_GET(1);
  __u64 new_bits=raw;__u8 new_tag=X86_SIM_TAG_SCALAR;
  if (direct_tag!=X86_SIM_TAG_SCALAR && direct_tag<X86_SIM_TAG_SPILLED_U8) {
   new_bits=(__u64)(uintptr_t)X86_SIM_L_SV_GET(1,direct_tag);
   new_tag=direct_tag==X86_SIM_TAG_SPILLED_SCALAR ? X86_SIM_TAG_SCALAR : direct_tag;
  }
  assert(old_bits==new_bits && old_tag==new_tag);cases++;
 }
 printf("generic and direct saved-cell restore agree: %u cases\n",cases);
}
