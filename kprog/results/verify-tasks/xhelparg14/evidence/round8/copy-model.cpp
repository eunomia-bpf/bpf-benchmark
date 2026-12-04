#include <initializer_list>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdio>
using __u8=uint8_t; using __u32=uint32_t; using __u64=uint64_t;
#define X86_SIM_LOCAL_BPF_H
#define __bpf__
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_MAP_VALUE 6
#define bpf_for(i,a,b) for ((i)=(a); (i)<int(b); ++(i))
static int calls, fault;
static int bpf_probe_read_kernel(void *out, unsigned n, const void *src) {
    assert(n==1);
    if (++calls==fault) { *(__u8*)out=0; return -1; }
    memcpy(out,src,n); return 0;
}
#include "formal/c/VerifierLoopShaping.h"
static uint64_t reference(uint8_t *d, const uint8_t *s, unsigned bound, bool scalar) {
    unsigned i=0; uint8_t b=0;
    for (;i<bound;) {
        if(scalar && ++calls==fault) b=0; else b=s[i];
        d[i++]=b; if(!b) break;
    }
    return (uint64_t(i)<<8)|b;
}
int main() {
    int cases=0;
    for(unsigned bound: {0U,1U,2U,31U,4095U})
    for(unsigned zero: {0U,1U,17U,4094U,8191U})
    for(int offset: {-1,0,1,4096})
    for(bool scalar: {false,true})
    for(int failure: {0,1,7,4095}) {
        alignas(8) uint8_t a[12288],b[12288];
        memset(a,37,sizeof(a)); a[4096+zero]=0; memcpy(b,a,sizeof(a));
        fault=failure; calls=0;
        auto expected=reference(a+4096+offset,a+4096,bound,scalar); int reads=calls;
        calls=0;
        auto dest=reinterpret_cast<x86_sim_bpf_byte_span*>(b+4096+offset);
        auto source=reinterpret_cast<const x86_sim_bpf_byte_span*>(b+4096);
        auto actual=x86_sim_bpf_copy_bytes(dest,source,bound,scalar ? X86_SIM_TAG_SCALAR : X86_SIM_TAG_MAP_VALUE);
        unsigned count=(actual>>8)&4095U, last=actual&255U; count %= bound+1U; if(last) count=bound; actual=(count<<8)|last; assert(expected==actual); assert(reads==calls); assert(!memcmp(a,b,sizeof(a))); ++cases;
    }
    printf("%d actual-header copy cases passed: bounds, first zero, overlap, recovered faults\n",cases);
}
