#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
static unsigned reads, choice;
#define bpf_for(i,a,b) for((i)=(a);(i)<(int)(b);++(i))
#define ARM64_SIM_L_UNSPECIFIED() ((++reads % 17)==choice)
#define bpf_probe_read_kernel(d,n,s) memcpy(d,s,n)
static __attribute__((noinline, section(".text.arm64_sim_bpf_copy_scalar8"))) __u64 arm64_sim_bpf_copy_scalar8(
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
int main(void){unsigned long cases=0; unsigned char src[4095];
struct arm64_sim_bpf_byte_span a,b;
for(unsigned n=0;n<=4095;n++) for(unsigned mode=0;mode<5;mode++) for(choice=0;choice<3;choice++){
memset(src,173,sizeof(src)); if(n && mode<4) src[(unsigned[]){0, n/2, n-1, n>1?1:0}[mode]]=0;
memset(&a,91,sizeof(a));memset(&b,91,sizeof(b));reads=0;
__u64 old=arm64_sim_bpf_copy_scalar8(&a,(uintptr_t)src,n,0,0); unsigned count=reads;reads=0;
__u64 packed=arm64_sim_bpf_copy_scalar8(&b,(uintptr_t)src,n,0,1);
__u64 normalized=(old&255)?((__u64)n<<8)|(old&255):(old&(4095ULL<<8));
assert(packed==normalized);assert(reads==count);assert(!memcmp(&a,&b,sizeof(a)));cases++;
}
printf("%lu helper comparisons passed: result, destination bytes, read choices\n",cases);
}
