#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
static unsigned seed, zero_at, calls, fault_disabled;
static __u64 original_source;
static int fault(void) { if(fault_disabled)return 0; seed=seed*1664525u+1013904223u; return (seed&31)==1; }
static long bpf_probe_read_kernel(void *out, unsigned n, const void *p) {
 __u64 at=(__u64)(uintptr_t)p-original_source;
 *(__u8 *)out=at==zero_at ? 0 : (unsigned char)((at*17u)%255u+1u);
 calls++; return 0;
}
#define ARM64_SIM_LOCAL_BPF_H
#define __bpf__
#define ARM64_SIM_L_UNSPECIFIED() fault()
#include "/var/tmp/kprog-worktrees/kprog-aloop/kprog/formal/c/VerifierLoopShaping.h"
static __u64 reference(__u8 *dest,__u64 source,__u32 bound) {
 __u64 counter=0; __u8 byte=0;
 for (;;) {
  if(counter==bound)break;
  __u64 next=counter+1, address=source+counter;
  if(address<4096 || fault())byte=0;
  else bpf_probe_read_kernel(&byte,1,(const void *)(uintptr_t)address);
  dest[counter]=byte;counter=next;
  if(!byte)break;
 }
 return counter<<8|byte;
}
int main(void) {
 __u32 bounds[]={0,1,2,31,4094,4095,4096,4097,8192};
 __u64 sources[]={0,4095,0x10000000ULL,UINT64_MAX-4};
 __u8 expected[8193],actual[8193];unsigned cases=0;
 for(unsigned b=0;b<sizeof(bounds)/sizeof(*bounds);b++)
 for(unsigned s=0;s<sizeof(sources)/sizeof(*sources);s++)
 for(unsigned z=0;z<4;z++)for(unsigned random=0;random<8;random++) {
  __u32 bound=bounds[b];original_source=sources[s];
  fault_disabled=random>=4;zero_at=z==0 ? UINT32_MAX : z==1 ? 0 : z==2 ? bound/2 : bound-1;
  memset(expected,0xa5,sizeof(expected));memset(actual,0xa5,sizeof(actual));
  seed=random;calls=0;__u64 want=reference(expected,original_source,bound);unsigned want_calls=calls,want_seed=seed;
  seed=random;calls=0;__u64 got=arm64_sim_bpf_copy_scalar8(actual,original_source,bound,bound<=4095 ? 4095 : UINT32_MAX);
  if(got!=want || calls!=want_calls || seed!=want_seed || memcmp(expected,actual,sizeof(actual))) {
   printf("mismatch bound=%u source=%llu z=%u seed=%u\n",bound,(unsigned long long)original_source,z,random);return 1;
  }
  cases++;
 }
 printf("copy equivalence: %u cases passed; counts 0..8192, byte exits, faults, address wrap, complete destination effects\n",cases);
 return 0;
}
