#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_VALUE_WORDS(M)
#define X86_SIM_STACK_BYTES 280U
#define KPROG_X86_STACK_WORDS(N) (((N)+7)/8)
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit23/kprog/verifier_range_shaping.h"
int main(void) {
 __u64 old[3]={0},rng=0x123456789abcdefULL; __u32 __x86_stack_value_tagw[X86_SIM_L_SV_TAGWORDS]={0};
 unsigned checks=0;
 for (unsigned n=0;n<100000;n++) {
  rng^=rng<<13; rng^=rng>>7; rng^=rng<<17;
  unsigned i=rng%35,t=(rng>>12)&255;
  old[i>>4]=(old[i>>4]&~(15ULL<<((i&15)*4)))|((__u64)(t&15)<<((i&15)*4));
  X86_SIM_L_SV_TAG_SET(i,t);
  for(unsigned j=0;j<35;j++) { if(X86_SIM_L_SV_TAG_GET(j)!=((old[j>>4]>>((j&15)*4))&15)) return 1; checks++; }
 }
 printf("{\"updates\":100000,\"cell_comparisons\":%u,\"slots\":35,\"old_bytes\":24,\"new_bytes\":%zu,\"status\":\"equal\"}\n",checks,sizeof(__x86_stack_value_tagw));
 return 0;
}
