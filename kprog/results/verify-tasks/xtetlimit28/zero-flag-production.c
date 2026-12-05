#include <stdint.h>
#include <stdio.h>
#define __u8 uint8_t
#define __u64 uint64_t
#define __bpf__
#if defined(__bpf__) || defined(__BPF__)
static __attribute__((always_inline)) inline __u8 x86_sim_bpf_zero_flag(__u64 value)
{
    __u64 sign_bits = value | (0ULL - value);
    __asm__("" : "+r"(sign_bits));
    return (sign_bits >> 63) ^ 1U;
}
#else
#define x86_sim_bpf_zero_flag(VALUE) ((VALUE) == 0)
#endif

#define zero x86_sim_bpf_zero_flag
int main(void) {
 unsigned long n=0; uint64_t seed=0x243f6a8885a308d3ULL;
 for(unsigned width=1;width<=8;width*=2) {
  uint64_t mask=UINT64_MAX >> (64-width*8);
  uint64_t edge[]={0,1,2,mask,mask>>1,(mask>>1)+1};
  for(unsigned a=0;a<6;a++) for(unsigned b=0;b<6;b++) {
   uint64_t x=edge[a],y=edge[b];
   if(zero(x)!=(x==0) || zero(x^y)!=(x==y) || zero((x-y)&mask)!=(((x-y)&mask)==0)) return 1;
   n+=3;
  }
  for(unsigned i=0;i<100000;i++) {
   seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;
   uint64_t x=seed&mask,y=(seed>>7)&mask;
   if(zero(x)!=(x==0) || zero(x^y)!=(x==y)) return 2;
   n+=2;
  }
 }
 printf("unsigned zero/equality identities: %lu cases passed\n",n);
}
