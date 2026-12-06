#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint8_t __u8;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_TAG_STACK 4U
#define X86_WIDTH_64 8
#define X86_WIDTH_32 4
#define X86_WIDTH_16 2
#define X86_WIDTH_8 1
#define X86_SIM_STACK_BYTES 280U
#define KPROG_X86_STACK_WORDS(B) ((B)/8)
#define X86_SIM_STACK_VALUE_WORDS(OP) OP(7)
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (sp)
#define X86_SIM_L_STACK_ADD_NATIVE_BASE(V) ((V)+=0x10000000U)
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit89/kprog/verifier_range_shaping.h"
int main(void) {
 X86_SIM_L_DECLARE_STACK_VALUES();
 const __u64 bits[]={0,1,0xff,0x100,0x80000000ULL,0x100000000ULL,0x8000000000000000ULL,~0ULL,0x123456789abcdef0ULL};
 const __u8 tags[]={0,9,10,11,12};
 unsigned cases=0;
 for(unsigned b=0;b<sizeof(bits)/sizeof(*bits);b++)
 for(unsigned t=0;t<sizeof(tags)/sizeof(*tags);t++)
 for(unsigned frame=0;frame<2;frame++) {
  __s64 sp=frame ? -216 : -280;
  __u64 native=bits[b],generic=native,special=native,flags=0xa5,other=0x1234;
  X86_SIM_L_SV_TAG_SET(7,tags[t]);
  X86_SIM_L_SV_PTR(7)=(void *)(uintptr_t)(tags[t]==9 ? native : tags[t]==0 ? 0 : native&0xff);
  struct x86_sim_stack_value saved=X86_SIM_L_STACK_VALUES_READ(56,X86_WIDTH_64);
  if(saved.tag!=X86_SIM_TAG_SCALAR) generic=(__u64)(uintptr_t)saved.pointer;
  X86_SIM_L_STACK_SCALAR_RESTORE_INTO(special,56);
  assert(generic==special && special==native);
  assert(flags==0xa5 && other==0x1234 && X86_SIM_L_SV_TAG_GET(7)==tags[t]);
  cases++;
 }
 printf("full-width restore equivalence: %u cases\n",cases);
}
