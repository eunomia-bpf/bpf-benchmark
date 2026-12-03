#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
static uint64_t current_source;
static int zero_at, fault_at;
static unsigned read_count;
static long bpf_probe_read_kernel(void *dest, unsigned size, const void *addr)
{
    uint64_t index=(uintptr_t)addr-current_source;
    if(size!=1 || index>=4095) abort();
    read_count++;
    if((int)index==fault_at) { *(uint8_t *)dest=0; return -1; }
    *(uint8_t *)dest=(int)index==zero_at ? 0 : index%255+1;
    return 0;
}
#define bpf_for(position, start, end) for ((position) = (start); (position) < (end); ++(position))
#define __bpf__ 1
#define X86_SIM_LOCAL_BPF_H 1
#include "/var/tmp/kprog-worktrees/kprog-xhelparg12/kprog/formal/c/VerifierLoopShaping.h"
int main(void)
{
    uint64_t sources[]={0,1,4095,4096,4097,INT64_MAX,1ULL<<63,UINT64_MAX-4095,UINT64_MAX-2,UINT64_MAX-1,UINT64_MAX};
    unsigned bounds[]={0,1,2,3,4094,4095};
    int stops[]={-1,0,1,2,4093,4094};
    unsigned cases=0;
    for(unsigned s=0;s<sizeof(sources)/sizeof(*sources);s++)
      for(unsigned b=0;b<sizeof(bounds)/sizeof(*bounds);b++)
       for(unsigned z=0;z<sizeof(stops)/sizeof(*stops);z++)
        for(unsigned f=0;f<sizeof(stops)/sizeof(*stops);f++) {
            uint8_t expected[4095]; struct x86_sim_bpf_byte_span actual;
            memset(expected,0xa5,sizeof(expected));memset(&actual,0xa5,sizeof(actual));
            current_source=sources[s];zero_at=stops[z];fault_at=stops[f];
            unsigned index=0;uint8_t value=0;
            read_count=0;
            while(index!=bounds[b]) {
                uint8_t next=0;long error=bpf_probe_read_kernel(&next,1,(void *)(uintptr_t)(current_source+index));
                value=error ? 0 : next;
                expected[index++]=value;
                if(!value)break;
            }
            unsigned expected_reads=read_count;read_count=0;
            uint64_t result=x86_sim_bpf_copy_bytes(&actual,(const void *)(uintptr_t)current_source,bounds[b]);
            uint64_t shaped = ((result >> 8) & 4095ULL) % ((bounds[b] & 4095ULL) + 1ULL);
            if (result & 255ULL) shaped = bounds[b] & 4095ULL;
            if (shaped != index) abort();
            if(result!=(((uint64_t)index<<8)|value) || read_count!=expected_reads || memcmp(expected,actual.byte,sizeof(expected))) {
                fprintf(stderr,"mismatch source=%u bound=%u zero=%d fault=%d\n",s,bounds[b],zero_at,fault_at);return 1;
            }
            cases++;
        }
    printf("passed %u recovered byte-loop cases: bytes, count, first-zero and error exit, read count, unchanged suffix\n",cases);
    return 0;
}
