#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(v,a,b) for ((v)=(a); (v)<(b); ++(v))
#define ARM64_SIM_L_UNSPECIFIED() 0
static int bpf_probe_read_kernel(void *d, unsigned n, const void *s) { memcpy(d,s,n); return 0; }
static __always_inline __u64 arm64_sim_bpf_copy_scalar8(
    struct arm64_sim_bpf_byte_span *dest __attribute__((btf_decl_tag("arg:nonnull"))),
    __u64 source, __u64 bound, int scalar_address, int full_count)
{
    __u32 limit = (__u32)bound & 4095U;
    __u32 copied = 0;
    __u8 last = 0;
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
        copied = cursor + 1U;
        last = value;
        if (!value || copied == limit)
            break;
    }
    /* Both native exits publish the same bounded counter representation. */
    __u32 count = (!last || full_count) ? copied : 0;
    return ((__u64)count << 8) | last;
}
int main(void) {
 unsigned cases=0; unsigned char src[4095]; struct arm64_sim_bpf_byte_span dst;
 for(unsigned n=0;n<4096;n++) for(unsigned choice=0;choice<5;choice++) for(int full=0;full<2;full++) {
  unsigned stop=choice==0?0:choice==1?1:choice==2?n/2:choice==3?(n?n-1:0):4095;
  memset(src,7,sizeof(src)); if(stop<4095) src[stop]=0; memset(&dst,0xa5,sizeof(dst));
  unsigned copied=stop<n?stop+1:n; unsigned last=copied?src[copied-1]:0;
  uint64_t want=((uint64_t)((!last||full)?copied:0)<<8)|last;
  uint64_t got=arm64_sim_bpf_copy_scalar8(&dst,(uintptr_t)src,n,0,full);
  if(got!=want||memcmp(dst.byte,src,copied)) return 1;
  for(unsigned j=copied;j<4095;j++) if(dst.byte[j]!=0xa5) return 2;
  cases++;
 }
 printf("copy exit equivalence: %u cases passed\n",cases); return 0;
}
