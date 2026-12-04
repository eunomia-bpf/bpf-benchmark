#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;
typedef uint32_t __u32;
typedef uint8_t __u8;
#define ARM64_SIM_LOCAL_BPF_H 1
#define X86_SIM_LOCAL_BPF_H 1
#define __bpf__ 1
#define ARM64_SIM_L_UNSPECIFIED() 0
#define bpf_for(i,a,b) for ((i)=(a);(i)<(int)(b);++(i))
static uintptr_t fault_begin, fault_end;
static long bpf_probe_read_kernel(void *dst, __u32 n, const void *src)
{
    uintptr_t p=(uintptr_t)src;
    if (n && p < fault_end && p+n > fault_begin) {
        memset(dst,0,n); return -14;
    }
    memmove(dst,src,n); return 0;
}
#include "VerifierLoopShaping.h"
static __u64 reference(unsigned char *dst, const unsigned char *src, unsigned n)
{
    unsigned done=0; unsigned char v=0;
    while (done<n) {
        bpf_probe_read_kernel(&v,1,src+done);
        dst[done++]=v;
        if (!v) break;
    }
    return ((__u64)done<<8)|v;
}
static int check(unsigned n, int shift, int zero, int fault, int arch)
{
    unsigned char input[12300], expected[12300], actual[12300];
    memset(input,0x5a,sizeof(input));
    for (unsigned i=0;i<n;i++) input[4100+i]=(i%253)+1;
    if (zero>=0) input[4100+zero]=0;
    memcpy(expected,input,sizeof(input)); memcpy(actual,input,sizeof(input));
    fault_begin=fault<0?0:(uintptr_t)(expected+4100+fault);
    fault_end=fault<0?0:(uintptr_t)(expected+4100+n);
    __u64 want=reference(expected+4100+shift,expected+4100,n);
    fault_begin=fault<0?0:(uintptr_t)(actual+4100+fault);
    fault_end=fault<0?0:(uintptr_t)(actual+4100+n);
    __u64 got=arch
       ?x86_sim_bpf_copy_bytes((void *)(actual+4100+shift),(uintptr_t)(actual+4100),n)
       :arm64_sim_bpf_copy_scalar8((void *)(actual+4100+shift),(uintptr_t)(actual+4100),n);
    if (want!=got || memcmp(expected,actual,sizeof(input))) {
        printf("FAIL arch=%d n=%u shift=%d zero=%d fault=%d\n",arch,n,shift,zero,fault);
        return 1;
    }
    return 0;
}
int main(void)
{
    unsigned cases=0;
    for(int arch=0;arch<2;arch++)
      for(unsigned n=0;n<=17;n++)
        for(int shift=-4;shift<=4;shift++)
          for(int zero=-1;zero<(int)n;zero++)
            for(int fault=-1;fault<(int)n;fault++,cases++)
              if(check(n,shift,zero,fault,arch)) return 1;
    for(int arch=0;arch<2;arch++)
      for(int shift=-1;shift<=1;shift++)
        for(int zero=-1;zero<=4094;zero+=4095)
          for(int fault=-1;fault<=4094;fault+=4095,cases++)
            if(check(4095,shift,zero,fault,arch)) return 1;
    printf("prefix-semantics\tpass\tcases=%u\n",cases);
    return 0;
}
