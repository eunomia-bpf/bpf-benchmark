#include <stdint.h>
#include <stdio.h>
int main(void) {
 uint64_t cases=0;
 for (uint64_t limit=0;limit<=4095;limit++)
  for(uint64_t count=0;count<=limit;count++)
   for(unsigned sample=0;sample<3;sample++) {
    uint64_t byte=sample==0?0:sample==1?1:255;
    uint64_t encoded=((limit-count)<<8)|byte;
    uint64_t decoded=((limit-((encoded>>8)&4095))<<8)|(encoded&255);
    if(decoded!=((count<<8)|byte))return 1;
    cases++;
   }
 printf("passed %llu requested/completed/byte boundary combinations\n",(unsigned long long)cases);
 return 0;
}
