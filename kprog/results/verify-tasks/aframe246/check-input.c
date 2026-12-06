
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(i,a,b) for(i=(a);i<(b);++i)
static unsigned sequence, fixture, reads;
static int unspecified(void) { return fixture==3 && sequence++==17; }
#define ARM64_SIM_L_UNSPECIFIED() unspecified()
static int bpf_probe_read_kernel(void *p,unsigned size,const void *source) {
 uintptr_t address=(uintptr_t)source; unsigned i=(unsigned)(address&4095);++reads;
 __u8 value=(fixture==1 && i==13)||(fixture==2&&i==2047)?0:(__u8)(1+i%255);
 memcpy(p,&value,size);return 0;
}
static __attribute__((noinline)) __u64 retained(
    struct arm64_sim_bpf_byte_span *dest,
    __u64 source, __u64 bound, int scalar_address, int full_count)
{
    __u32 limit = (__u32)bound & 4095U;
    __u64 result = 0;
    int next;
    /* Keep ordinary probe loads in their callers. This sole static helper
     * receives only the copy coordinates and returns the native exit value. */
    /* A constant iterator extent gives every call the same position range.
     * The native bound still decides whether a byte is accessed. */
    bpf_for(next, 0, 4095) {
        __u32 cursor = (__u32)next;
        if (cursor >= limit) break;
        __u8 byte = 0;
        __u64 address = source + cursor;
        if ((scalar_address && address < 4096ULL) || ARM64_SIM_L_UNSPECIFIED())
            byte = 0;
        else
            bpf_probe_read_kernel(&byte, sizeof(byte), (const void *)(long)address);
        dest->byte[cursor] = byte;
        if (!byte || cursor + 1U == limit) {
            __u32 count = (!byte || full_count) ? cursor + 1U : 0;
            result = ((__u64)count << 8) | byte;
            break;
        }
    }
    return result;
}static __attribute__((noinline)) __u64 changed(
    struct arm64_sim_bpf_byte_span *dest,
    __u64 source, __u32 coordinates)
{
    __u32 limit = coordinates & 4095U;
    int next;
    /* Keep ordinary probe loads in their callers. This sole static helper
     * receives only the copy coordinates and returns the native exit value. */
    /* The bound and address/count modes share one scalar coordinate.
     * The iterator produces exactly the native destination positions. */
    bpf_for(next, 0, limit) {
        __u32 cursor = (__u32)next;
        __u8 byte = 0;
        __u64 address = source + cursor;
        if (((coordinates & 4096U) && address < 4096ULL) || ARM64_SIM_L_UNSPECIFIED())
            byte = 0;
        else
            bpf_probe_read_kernel(&byte, sizeof(byte), (const void *)(long)address);
        dest->byte[cursor] = byte;
        if (!byte || cursor + 1U == limit) {
            /* The packed value is produced only at a native exit. */
            __u32 result = byte;
            if (!byte || (coordinates & 8192U))
                result |= (cursor + 1U) << 8;
            return result;
        }
    }
    return 0;
}
int main(void) {
 struct arm64_sim_bpf_byte_span a,b; unsigned long cases=0;
 for(unsigned limit=0;limit<=4095;limit++) for(fixture=0;fixture<4;fixture++)
 for(unsigned scalar=0;scalar<2;scalar++) for(unsigned full=0;full<2;full++) for(unsigned mode=0;mode<6;mode++) {
  __u64 bases[]={0,4095,4096,0x100000,UINT64_MAX-2047,UINT64_MAX};__u64 base=bases[mode];memset(&a,0xa5,sizeof(a));memset(&b,0xa5,sizeof(b));
  sequence=reads=0;__u64 x=retained(&a,base,limit,scalar,full);unsigned n=reads,q=sequence;
  sequence=reads=0;__u64 y=changed(&b,base,limit | (scalar << 12) | (full << 13));
  if(x!=y || n!=reads || q!=sequence || memcmp(&a,&b,sizeof(a)))abort();cases++;
 }
 printf("PASS %lu bound, scalar-address, fault-choice and exit-mode differential cases\n",cases);
}
