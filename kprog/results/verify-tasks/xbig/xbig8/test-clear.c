#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint8_t __u8;typedef uint64_t __u64;typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_STACK_BYTES 16
#define KPROG_X86_STACK_WORDS(N) (((N)+7)/8)
#define X86_SIM_STACK_VALUE_WORDS(M) M(0) M(1)
#include "../../../../verifier_range_shaping.h"
int main(void) {
 X86_SIM_L_DECLARE_STACK_VALUES();
 unsigned cases=0;
 for(unsigned t=0;t<13;++t) for(unsigned other=0;other<13;++other) {
  X86_SIM_L_SV_PTR(0)=t?(void *)(uintptr_t)(t*123):0;
  X86_SIM_L_SV_TAG_SET(0,t);
  X86_SIM_L_SV_PTR(1)=other?(void *)(uintptr_t)(other*321):0;
  X86_SIM_L_SV_TAG_SET(1,other);
  X86_SIM_L_SV_CLEAR_ONE(0)
  assert(X86_SIM_L_SV_TAG_GET(0)==0 && X86_SIM_L_SV_PTR(0)==0);
  assert(X86_SIM_L_SV_TAG_GET(1)==other);
  assert(X86_SIM_L_SV_PTR(1)==(other?(void *)(uintptr_t)(other*321):0));
  X86_SIM_L_SV_CLEAR_ONE(0)
  assert(X86_SIM_L_SV_TAG_GET(0)==0 && X86_SIM_L_SV_PTR(0)==0);
  ++cases;
 }
 printf("%u packed-tag combinations preserve invalidation, repeated clear and adjacent cells\n",cases);
}
