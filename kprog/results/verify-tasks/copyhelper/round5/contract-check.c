#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
#undef __always_inline
#define __always_inline __attribute__((always_inline)) inline
#define bpf_for(i,a,b) for(i=(a);i<(int)(b);++i)
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
struct x86_sim_bpf_byte_span { __u8 byte[4095]; };
static unsigned long origin; static int fault_start,forced_failure,choice_at,choice_pos;
#define ARM64_SIM_L_UNSPECIFIED() (choice_pos++==choice_at)
static int bpf_probe_read_kernel(void *d,unsigned n,const void *s) {
 unsigned long off=(unsigned long)s-origin;
 if((fault_start>=0 && off+n>(unsigned)fault_start) || (forced_failure && n>1)) {memset(d,0,n);return -1;}
 memcpy(d,s,n);return 0;
}
static __u64 reference(unsigned char *d,unsigned char *s,unsigned n,int arm) {
 unsigned i=0;unsigned char v=0;
 for(;i<n;) {if(arm && (int)i==choice_at)v=0;else bpf_probe_read_kernel(&v,1,s+i);d[i++]=v;if(!v)break;}
 return ((__u64)i<<8)|v;
}

#define ARM64_SIM_TAG_MAP_VALUE 3
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_L_REG_TAG_INTO(V,R) ((V)=tags[R])
#define ARM64_SIM_L_READ_REG(R) (bound)
#define ARM64_SIM_L_READ_REG_PTR_INTO(V,R) ((V)=dest)
#define ARM64_SIM_L_READ_REG_RAW_INTO(V,R) ((V)=(unsigned long)source)
static volatile unsigned bound,tags[2];
static __always_inline __u64 arm64_sim_bpf_copy_scalar8(
    struct arm64_sim_bpf_byte_span *dest,
    __u64 source, __u64 bound)
{
    __u32 limit = (__u32)bound & 4095U;
    __u32 index = 0;
    __u8 value = 0;
    int next;
    bpf_for(next, 0, limit) {
        index = (__u32)next;
        __u64 address = source + index;
        if (address < 4096ULL || ARM64_SIM_L_UNSPECIFIED())
            value = 0;
        else
            bpf_probe_read_kernel(&value, sizeof(value), (const void *)(long)address);
        dest->byte[index++] = value;
        if (!value) break;
    }
    return ((__u64)index << 8) | value;
}
#define ARM64_SIM_L_COPY_SCALAR8_INTO(HANDLED, RESULT, BOUND, SOURCE, DEST) \
    do { \
        __u8 __a64_copy_stag, __a64_copy_dtag; \
        ARM64_SIM_L_REG_TAG_INTO(__a64_copy_stag, (SOURCE)); \
        ARM64_SIM_L_REG_TAG_INTO(__a64_copy_dtag, (DEST)); \
        __u64 __a64_copy_limit = ARM64_SIM_L_READ_REG(BOUND); \
        int __a64_copy_contract = __a64_copy_limit <= 4095ULL && \
            __a64_copy_stag == ARM64_SIM_TAG_SCALAR && __a64_copy_dtag == ARM64_SIM_TAG_MAP_VALUE; \
        (HANDLED) = 0; \
        if (__a64_copy_contract) { \
            void *__a64_copy_dest; __u64 __a64_copy_source; \
            ARM64_SIM_L_READ_REG_PTR_INTO(__a64_copy_dest, (DEST)); \
            ARM64_SIM_L_READ_REG_RAW_INTO(__a64_copy_source, (SOURCE)); \
            (RESULT) = arm64_sim_bpf_copy_scalar8(__a64_copy_dest, __a64_copy_source, __a64_copy_limit); \
            asm volatile("" : "+r"(RESULT)); \
            (HANDLED) = 1; \
        } \
    } while (0)
static __attribute__((noinline)) int invoke(unsigned char *dest,unsigned char *source,__u64 *out) {
 int handled;ARM64_SIM_L_COPY_SCALAR8_INTO(handled,*out,0,0,1);return handled;
}
int main(void) {
 unsigned cases=0,lengths[]={0,1,2,15,16,4094,4095,4096};
 for(unsigned i=0;i<8;i++)for(unsigned st=0;st<2;st++)for(unsigned dt=0;dt<2;dt++) {
  unsigned char a[4100],b[4100],source[4100];memset(a,85,sizeof(a));memset(b,85,sizeof(b));memset(source,65,sizeof(source));source[1]=0;
  bound=lengths[i];tags[0]=st?2:0;tags[1]=dt?2:3;
  __u64 got=0,want=0;fault_start=-1;forced_failure=0;choice_at=-1;choice_pos=0;origin=(unsigned long)source;
  int handled=invoke(b,source,&got);int expected=bound<=4095 && !st && !dt;
  if(handled!=expected)return 1;
  if(expected)want=reference(a,source,bound,1);
  if(memcmp(a,b,sizeof(a)) || got!=want)return 2;
  cases++;
 }
 printf("%u runtime copy-contract cases passed: dynamic native bounds and tags, zero length, out-of-range fallback, bytes and result\n",cases);return 0;
}
