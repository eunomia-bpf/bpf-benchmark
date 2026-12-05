#include <stdint.h>
#include <stdio.h>
int main(void) {
 unsigned cases=0;
 for (unsigned initial=0; initial<=99999; initial=initial==0?1:initial==1?31:initial==31?99999:100000) {
  uint32_t native=initial;
  for (unsigned i=0; i<=initial; ++i) {
   uint32_t before=native; unsigned char borrow;
   __asm__ volatile ("subl $1, %0; setb %1" : "+r"(native), "=qm"(borrow) : : "cc");
   uint32_t header=initial-i;
   if (before!=header || native!=(uint32_t)(header-1U) || borrow!=(header==0)) return 1;
   ++cases;
  }
 }
 printf("native SUB/SETB states: %u\n",cases); return 0;
}
