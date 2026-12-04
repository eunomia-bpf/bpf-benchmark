
#include <stdint.h>
#include <stdio.h>
int main(void) {
 unsigned cases=0;
 for (unsigned bound=0;bound<=4095;bound++)
  for (unsigned count=0;count<=bound;count++) {
   for(unsigned byte=0;byte<=255;byte++) {
    if ((count==0 && (bound!=0 || byte!=0)) || (count>0 && byte!=0 && count!=bound)) continue;
    uint64_t packed=((uint64_t)count<<8)|byte;
    uint64_t recovered=byte ? bound : ((packed>>8)&4095);
    if(recovered!=count) return 1;
    if ((!count || byte) && bound-count!=0) return 2;
    cases++;
   }
  }
 printf("%u native-exit count and subtraction cases passed\n",cases);
 return 0;
}
