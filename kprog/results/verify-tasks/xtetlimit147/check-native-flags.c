#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "x86_sub_flags.h"
#include "x86_aux_flags.h"
struct result { uint64_t value, flags; };
extern struct result native_count(uint32_t n,uint32_t r);
static unsigned long checks;
static void check(uint32_t n,uint32_t r) {
 struct result actual=native_count(n,r);
 uint32_t amount=(n<r?n:r)+(n<r), value=n<r?r-n-1U:0;
 uint64_t cf,zf,sf,of;
 KPROG_X86_SET_SUB_FLAGS(cf,zf,sf,of,r,amount,value,0x80000000U);
 uint64_t pf=KPROG_X86_PARITY(value),af=KPROG_X86_AUX_CARRY(r,amount,value);
 uint64_t flags=cf|(pf<<2)|(af<<4)|(zf<<6)|(sf<<7)|(of<<11);
 if(actual.value!=value || (actual.flags&0x8d5)!=flags) {
  fprintf(stderr,"mismatch n=%u r=%u value=%llu expected=%u flags=%llx expected=%llx\n",n,r,(unsigned long long)actual.value,value,(unsigned long long)(actual.flags&0x8d5),(unsigned long long)flags);exit(1);
 }
 checks++;
}
int main(void) {
 for(uint32_t n=0;n<256;n++)for(uint32_t r=0;r<256;r++)check(n,r);
 uint32_t cases[]={0,1,127,128,4095,4096,4097,0x7fffffff,0x80000000,0xfffffffe,0xffffffff};
 for(unsigned i=0;i<sizeof(cases)/sizeof(*cases);i++)for(unsigned j=0;j<sizeof(cases)/sizeof(*cases);j++)check(cases[i],cases[j]);
 uint32_t seed=147;
 for(unsigned i=0;i<200000;i++) { seed=seed*1664525U+1013904223U;uint32_t n=seed;seed=seed*1664525U+1013904223U;check(n,seed); }
 printf("{\"native_result_and_six_flag_checks\":%lu,\"status\":\"passed\"}\n",checks);
}
