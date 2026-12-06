#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
static uint8_t lowered_zf(uint32_t a, uint32_t b) {
 uint64_t word = (uint32_t)((uint64_t)a-(uint64_t)b);
 __asm__("subq $1,%0\n\tshrq $63,%0" : "+r"(word));
 return word;
}
static void check(uint32_t a,uint32_t b,unsigned *count) {
 uint8_t expected; uint32_t scratch=a;
 __asm__("subl %2,%0\n\tsete %1" : "+r"(scratch),"=qm"(expected) : "r"(b) : "cc");
 if(lowered_zf(a,b)!=expected) { fprintf(stderr,"mismatch %u %u\n",a,b);exit(1); }
 ++*count;
}
int main(void) {
 uint32_t edges[]={0,1,2,0x7ffffffe,0x7fffffff,0x80000000,0x80000001,0xfffffffe,0xffffffff};
 unsigned count=0;for(unsigned i=0;i<9;i++)for(unsigned j=0;j<9;j++)check(edges[i],edges[j],&count);
 uint32_t s=0x17a9;for(unsigned i=0;i<65536;i++) { s=s*1664525u+1013904223u;uint32_t a=s;s=s*1664525u+1013904223u;check(a,s,&count);check(a,a,&count); }
 printf("{\"native_cmp_pairs\":%u,\"mismatches\":0}\n",count);
}
