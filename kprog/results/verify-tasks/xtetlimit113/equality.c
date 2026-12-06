#include <stdint.h>
#include <stdio.h>
static uint64_t word(uint64_t x) { return (x | (0-x)) >> 63 ^ 1; }
int main(void) {
 uint64_t v[]={0,1,2,0xffffffffULL,0x100000000ULL,0x7fffffffffffffffULL,0x8000000000000000ULL,~0ULL};
 unsigned n=0;
 for(unsigned i=0;i<8;i++)for(unsigned j=0;j<8;j++) {
  uint64_t a=v[i],b=v[j];
  if(word(a^b)!=(a==b))return 1;
  if((word(a^b)^1)!=(a!=b))return 2;
  n++;
 }
 uint64_t x=0x1945cebadULL;
 for(unsigned i=0;i<100000;i++) {
  x^=x<<13;x^=x>>7;x^=x<<17;uint64_t a=x;
  x^=x<<13;x^=x>>7;x^=x<<17;uint64_t b=(i&1)?x:a;
  if(word(a^b)!=(a==b))return 3;n++;
 }
 printf("scalar equality checks: %u passed\n",n);return 0;
}
