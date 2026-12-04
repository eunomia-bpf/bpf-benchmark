#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64;
typedef uint8_t __u8;
struct binding { __u64 *tagw; };
#define X86_SIM_L_SV_TAGWORD(K) (__x86_bind->tagw[(K)])
#define X86_SIM_L_NIBBLE_GET(WORD, I) ((__u8)(((WORD) >> (((I) & 15U) * 4U)) & 15U))
#define X86_SIM_L_SV_TAG_GET(I) \
    (__builtin_constant_p(X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD((I) >> 4), (I))) ? \
     X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD((I) >> 4), (I)) : \
     X86_SIM_L_NIBBLE_GET(*(volatile __u64 *)&X86_SIM_L_SV_TAGWORD((I) >> 4), (I)))
static unsigned read_tag(struct binding *__x86_bind,unsigned i) { return X86_SIM_L_SV_TAG_GET(i); }
unsigned known_tag(void) { __u64 words[2]={6,0}; struct binding bind={words}; return read_tag(&bind,0); }
int main(void) {
 __u64 words[2],state=1;struct binding bind={words};unsigned cases=0;
 for(unsigned n=0;n<256;n++) {
  for(unsigned k=0;k<2;k++) {state=state*6364136223846793005ULL+1;words[k]=state;}
  for(unsigned i=0;i<32;i++) {
   const unsigned char *bytes=(const unsigned char *)words;
   unsigned want=(bytes[i/2] >> ((i%2)*4)) & 15;
   if(read_tag(&bind,i)!=want)return 1;cases++;
  }
 }
 if(known_tag()!=6)return 2;
 printf("tag getter: %u dynamic nibble cases and constant tag passed\n",cases);
}
