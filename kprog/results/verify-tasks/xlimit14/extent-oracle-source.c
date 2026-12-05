#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
struct x86_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(p,a,b) for((p)=(a);(p)<(b);++(p))
static int zero_at;static __u64 source_base, read_count, read_hash;
static int bpf_probe_read_kernel(void *d, unsigned long n,const void *s){ read_count++;read_hash=read_hash*131+((__u64)(uintptr_t)s-source_base); *(unsigned char*)d=((__u64)(uintptr_t)s-source_base==(__u64)zero_at)?0:90;return 0;}
static __attribute__((always_inline)) inline __u64 before(
    struct x86_sim_bpf_byte_span *dest, __u64 source, __u64 bound)
{
    __u32 limit = (__u32)bound & 4095U, completed = 0;
    __u8 value = 0;
    int position;
    bpf_for(position, 0, 4095) {
        __u32 cursor = (__u32)position;
        asm volatile("" : "+r"(cursor));
        /* Native positions are below a bound of at most 4095. */
        cursor %= 4095U;
        if (cursor >= limit) break;
        (void)bpf_probe_read_kernel(&value, sizeof(value),
            (const void *)(long)(source + cursor));
        ((volatile __u8 *)dest->byte)[cursor] = value;
        completed = cursor + 1U;
        if (!value) break;
    }
    return ((__u64)completed << 8) | value;
}
static __attribute__((always_inline)) inline __u64 after(
    struct x86_sim_bpf_byte_span *dest, __u64 source, __u64 bound)
{
    __u32 limit = (__u32)bound & 4095U;
    __u64 result = 0;
    int position;
    bpf_for(position, 0, limit) {
        /* The native extent is at most 4095; positions are below that extent. */
        __u32 cursor = (__u32)position;
        __u8 value = 0;
        (void)bpf_probe_read_kernel(&value, sizeof(value),
            (const void *)(long)(source + cursor));
        ((volatile __u8 *)dest->byte)[cursor] = value;
        if (!value || cursor + 1U == limit) {
            result = ((__u64)(cursor + 1U) << 8) | value;
            break;
        }
    }
    return result;
}
int main(void){unsigned count=0; struct x86_sim_bpf_byte_span a,b;
for(unsigned bound=0;bound<=4095;bound++)for(unsigned choice=0;choice<4;choice++){
 zero_at=choice==0?-1:choice==1?0:choice==2?bound/2:(int)bound-1;
 source_base=UINT64_MAX-2048;memset(&a,165,sizeof(a));memset(&b,165,sizeof(b));
 read_count=read_hash=0;__u64 x=before(&a,source_base,bound),nc=read_count,hc=read_hash;read_count=read_hash=0;__u64 y=after(&b,source_base,bound);
 if(x!=y||memcmp(&a,&b,sizeof(a))||nc!=read_count||hc!=read_hash){printf("mismatch bound=%u choice=%u\n",bound,choice);return 1;}count++;
}printf("matched %u cases: bounds 0..4095; nonzero, first/middle/final zero; address wrap; return, destination bytes, read count and read sequence\n",count);return 0;}
