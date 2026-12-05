
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
#define __noinline __attribute__((noinline))
struct bpf_iter_num { int current, end, output; };
static int bpf_iter_num_new(struct bpf_iter_num *it,int start,int end) {it->current=start;it->end=end;return 0;}
static int *bpf_iter_num_next(struct bpf_iter_num *it) {if(it->current>=it->end)return 0;it->output=it->current++;return &it->output;}
static void bpf_iter_num_destroy(struct bpf_iter_num *it) {(void)it;}
static const unsigned char *input; static int fault_at, reads;
static int bpf_probe_read_kernel(void *out,int size,const void *src) {reads++;if((const unsigned char*)src==input+fault_at){memset(out,0,size);return -1;}memcpy(out,src,size);return 0;}
#define bpf_for(i, start, end) for (								\
	/* initialize and define destructor */							\
	struct bpf_iter_num ___it __attribute__((aligned(8), /* enforce, just in case */	\
						 cleanup(bpf_iter_num_destroy))),		\
	/* ___p pointer is necessary to call bpf_iter_num_new() *once* to init ___it */		\
			    *___p __attribute__((unused)) = (					\
				bpf_iter_num_new(&___it, (start), (end)),			\
	/* this is a workaround for Clang bug: it currently doesn't emit BTF */			\
	/* for bpf_iter_num_destroy() when used from cleanup() attribute */			\
				(void)bpf_iter_num_destroy, (void *)0);				\
	({											\
		/* iteration step */								\
		int *___t = bpf_iter_num_next(&___it);						\
		/* termination and bounds check */						\
		(___t && ((i) = *___t, (i) >= (start) && (i) < (end)));				\
	});											\
)
static __noinline __u64
old_copy(void *destination, __u64 source, __u32 bound)
{
    __u8 value = 0;
    int index;
    bpf_for(index, 0, bound) {
        bpf_probe_read_kernel(&value, sizeof(value), (const void *)(source + (__u32)index));
        *(volatile __u8 *)((__u8 *)destination + (__u32)index) = value;
        if (!value)
            return ((__u64)((__u32)index + 1U) << 8);
    }
    return ((__u64)bound << 8) | value;
}
static __noinline __u64
new_copy(void *destination, __u64 source, __u32 bound)
{
    __u8 value = 0;
    int index;
    /* Unsigned comparison carries both bounds for the nonnegative iterator. */
    bpf_for(index, 0U, bound) {
        bpf_probe_read_kernel(&value, sizeof(value), (const void *)(source + (__u32)index));
        *(volatile __u8 *)((__u8 *)destination + (__u32)index) = value;
        if (!value)
            return ((__u64)((__u32)index + 1U) << 8);
    }
    return ((__u64)bound << 8) | value;
}

int main(void) {
 unsigned char src[513],a[513],b[513];unsigned cases=0;
 input=src;
 for(unsigned n=0;n<=512;n++)for(int zero=-1;zero<(int)n;zero++) {
  memset(src,0x7f,sizeof src);if(zero>=0)src[zero]=0;
  fault_at=(zero%7==0)?zero/2:-1;
  memset(a,0xcc,sizeof a);memset(b,0xcc,sizeof b);
  reads=0;uint64_t x=old_copy(a,(uintptr_t)src,n);int ra=reads;
  reads=0;uint64_t y=new_copy(b,(uintptr_t)src,n);int rb=reads;
  if(x!=y||ra!=rb||memcmp(a,b,sizeof a))return 1;
  cases++;
 }
 printf("copy result, stores, and read order/count agree: %u cases\n",cases);
 unsigned bounds[]={0,1,2,255,256,512,0x7fffffff},indices[]={0,1,255,512,0x7fffffff,0x80000000,0xffffffff};
 unsigned predicates=0;
 for(unsigned j=0;j<7;j++)for(unsigned k=0;k<7;k++) {int i=(int)indices[k];unsigned n=bounds[j];if((i>=0 && (unsigned)i<n)!=((unsigned)i>=0U&&(unsigned)i<n))return 2;predicates++;}
 printf("iterator predicates agree: %u signed-boundary cases\n",predicates);
 return 0;
}
