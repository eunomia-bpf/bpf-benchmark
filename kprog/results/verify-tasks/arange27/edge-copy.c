#include <stdint.h>
#include <string.h>
#include <stdio.h>
#define __u8 uint8_t
#define __u32 uint32_t
#define __u64 uint64_t
#define __always_inline inline __attribute__((always_inline))
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(i,a,b) for((i)=(a);(i)<(b);++(i))
static unsigned pos,choice,readpos,fail,zeroat;
static uint64_t origin;
#define ARM64_SIM_L_UNSPECIFIED() (pos++==choice)
static int probe(void *dst,unsigned n,const void *src){
 unsigned i=(uint64_t)(uintptr_t)src-origin;readpos++;
 *(unsigned char*)dst=(i==fail||i==zeroat)?0:123;return i==fail?-1:0;
}
#define bpf_probe_read_kernel probe
static __always_inline __u64 arm64_sim_bpf_copy_scalar8(
    struct arm64_sim_bpf_byte_span *dest __attribute__((btf_decl_tag("arg:nonnull"))),
    __u64 source, __u64 bound, int scalar_address, int full_count)
{
    __u32 limit = (__u32)bound & 4095U;
    __u64 result = 0;
    int next;
    /* Retain the native prefix and publish its result only at a native exit.
     * A byte from a continuing iteration is dead before the next read. */
    bpf_for(next, 0, limit) {
        /* The iterator covers exactly the native positions below limit. */
        __u32 cursor = (__u32)next;
        __u8 value = 0;
        __u64 address = source + cursor;
        if ((scalar_address && address < 4096ULL) || ARM64_SIM_L_UNSPECIFIED())
            value = 0;
        else
            bpf_probe_read_kernel(&value, sizeof(value), (const void *)(long)address);
        dest->byte[cursor] = value;
        if (!value) {
            result = (__u64)(cursor + 1U) << 8;
            break;
        }
        if (cursor + 1U == limit) {
            result = full_count ? ((__u64)limit << 8) | value : value;
            break;
        }
    }
    return result;
}


int main(void){
 static unsigned char actual[4100],expected[4100];unsigned cases=0;
 uint64_t bases[]={0,4090,UINT64_MAX-2047,0xffff800000000000ULL};
 for(unsigned bound=0;bound<=4095;bound++)
 for(unsigned b=0;b<4;b++)for(unsigned scalar=0;scalar<2;scalar++)
 for(unsigned mode=0;mode<4;mode++){
 origin=bases[b];choice=mode==0?5000:mode==1?0:mode==2?bound/2:bound;
 fail=mode==3?bound/3:5000;zeroat=mode==2?bound/2:5000;
 pos=readpos=0;memset(actual,77,sizeof(actual));memset(expected,77,sizeof(expected));
 uint64_t got=arm64_sim_bpf_copy_scalar8((void*)actual,origin,bound,scalar,1);
 unsigned count=0,choices=0,reads=0;unsigned char value=0;
 while(count<bound){uint64_t addr=origin+count;value=0;
  if(!(scalar&&addr<4096)){unsigned fault=choices++==choice;
   if(!fault){reads++;value=(count==fail||count==zeroat)?0:123;}}
  expected[count++]=value;if(!value)break;
 }
 uint64_t want=((uint64_t)count<<8)|value;
 if(got!=want||memcmp(actual,expected,sizeof(actual))||pos!=choices||readpos!=reads){
 printf("mismatch bound=%u base=%u scalar=%u mode=%u\n",bound,b,scalar,mode);return 1;}
 cases++;
 }printf("%u cases passed: unsigned address wrap, scalar low addresses, read failures, choices, bytes, extent and result\n",cases);
}