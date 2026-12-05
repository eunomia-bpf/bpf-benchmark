#include <stdint.h>
#include <stdio.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_VALUE_WORDS(X)
#define KPROG_X86_STACK_WORDS(X) (((X)+7U)/8U)
#define X86_SIM_STACK_BYTES 248U
#include "kprog/verifier_range_shaping.h"
int main(void) {
 x86_sim_tag_word __x86_stack_value_tagw[X86_SIM_L_SV_TAGWORDS]={0};
 unsigned tests=0;
 for(unsigned base=0;base<31;base++) for(unsigned tag=0;tag<256;tag++) {
  for(unsigned i=0;i<31;i++) X86_SIM_L_SV_TAG_SET(i,i);
  X86_SIM_L_SV_TAG_SET(base,tag);
  for(unsigned i=0;i<31;i++) { tests++; if(X86_SIM_L_SV_TAG_GET(i)!=((i==base?tag:i)&15U))return 1; }
 }
 printf("word_bits=%zu words=%u bytes=%zu assertions=%u\n",sizeof(x86_sim_tag_word)*8,X86_SIM_L_SV_TAGWORDS,sizeof(__x86_stack_value_tagw),tests);
 return 0;
}
