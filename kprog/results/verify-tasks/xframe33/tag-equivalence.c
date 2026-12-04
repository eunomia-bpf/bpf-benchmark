#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint8_t __u8; typedef uint32_t __u32;
#define X86_SIM_L_NIBBLE_GET(WORD, I) ((__u8)(((WORD) >> (((I) & 7U) * 4U)) & 15U))
#define X86_SIM_L_NIBBLE_SET(WORD, I, T) \
    do { __u32 __x86_nb_w = (WORD); \
         __x86_nb_w &= ~(15U << (((I) & 7U) * 4U)); \
         __x86_nb_w |= (__u32)((T) & 15U) << (((I) & 7U) * 4U); \
         (WORD) = __x86_nb_w; } while (0)

int main(void) {
 uint32_t state=1; unsigned long checks=0;
 for(unsigned n=1;n<=129;n++) {
  uint32_t words[17]={0}; uint8_t reference[129]={0};
  for(unsigned j=0;j<8192;j++) {
   state=state*1664525U+1013904223U;unsigned i=state%n;
   state=state*1664525U+1013904223U;unsigned t=state>>24;
   X86_SIM_L_NIBBLE_SET(words[i>>3],i,t); reference[i]=t&15;
   for(unsigned k=0;k<n;k++) {assert(X86_SIM_L_NIBBLE_GET(words[k>>3],k)==reference[k]);checks++;}
  }
 }
 printf("packed tag equivalence: %lu checks passed\n",checks);
}
