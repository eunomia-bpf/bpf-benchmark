#include <stdint.h>
#include <string.h>
#include <stdio.h>
#define __u8 uint8_t
#define __u32 uint32_t
#define __u64 uint64_t
#define __always_inline inline __attribute__((always_inline))
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(i,a,b) for((i)=(a);(i)<(b);++(i))
static unsigned pos,fault;
#define ARM64_SIM_L_UNSPECIFIED() (pos++==fault)
#define bpf_probe_read_kernel(dst,size,src) memcpy(dst,src,size)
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
 static unsigned char src[4095],actual[4100],expected[4100]; unsigned cases=0;
 for(unsigned bound=0;bound<=4095;bound++) for(unsigned full=0;full<2;full++) for(unsigned mode=0;mode<12;mode++){
  memset(src,123,sizeof(src)); unsigned z=mode%3==0?0:mode%3==1?bound/2:4095;
  if(z<4095)src[z]=0;
  fault=mode/3==0?5000:mode/3==1?0:mode/3==2?bound/2:bound;pos=0;
  memset(actual,77,sizeof(actual));memset(expected,77,sizeof(expected));
  __u64 got=arm64_sim_bpf_copy_scalar8((void*)actual,(uintptr_t)src,bound,0,full);
  unsigned count=0;unsigned char value=0;
  while(count<bound){value=count==fault?0:src[count];expected[count++]=value;if(!value)break;}
  __u64 want=value && !full ? value : ((__u64)count<<8)|value;
  if(got!=want||memcmp(actual,expected,sizeof(actual))||pos!=count)return 1;cases++;
 }
 puts("98304 copy differential cases passed: bound, bytes, extent, result and read-choice count");return 0;
}
