#define ARM64_SIM_L_ADDRESS_OPACITY(VALUE) asm volatile("" : "+r"(VALUE))
typedef unsigned long U;
__attribute__((noinline)) U observe(U p) {
 void *q=(void *)(p+16);
 ARM64_SIM_L_ADDRESS_OPACITY(q);
 return q == (void *)0;
}
#ifdef HOST
#include <assert.h>
int main(void) { U x[]={0,1,~0UL,~15UL,~23UL,0xffff000012345600UL}; for (int i=0;i<6;i++) assert(observe(x[i]) == (x[i]+16==0)); }
#endif
