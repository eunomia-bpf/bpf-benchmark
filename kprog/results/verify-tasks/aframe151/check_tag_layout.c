#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define ARM64_SIM_STACK_BYTES 400U
#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((C)+7U)/8U)
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) ((2U+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)+15U)/16U)*8U)
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((arm64_sim_tag_word *)(void *)&__a64_stack_tag[((__u64)(INDEX)==24ULL ? 0ULL : (__u64)(INDEX)==9ULL ? 1ULL : 2ULL+((__u64)(INDEX)>>4))*8U])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) do { __u64 __ti=(INDEX); __u32 __ts=(__ti==24ULL || __ti==9ULL) ? 0U : (__ti&15U)*4U; (OUTPUT)=(__u8)((*ARM64_SIM_L_TAG_WORD_PTR(__ti)>>__ts)&15U); } while (0)
/* A compile-time tag-word index needs one fixed access even when its nibble
 * varies. The remaining indexes use the complete masked update below. */
/* Fixed tag-word accesses keep byte-store offsets out of local pointer
 * selection. The zero mask selects exactly the original destination word;
 * all other words retain every bit, including the independent return tag. */
/* Emit the completed zero mask as unsigned arithmetic. Keeping both final
 * operations together retains their value through backend selection. */
#define ARM64_SIM_L_TAG_ZERO_MASK(VALUE) \
    (__builtin_constant_p((__u64)(VALUE) == 0ULL) ? \
     ((__u64)(VALUE) == 0ULL ? ~0ULL : 0ULL) : \
     ({ __u64 __tz=(VALUE); __u64 __to=__tz | (0ULL-__tz); \
        asm volatile("%0 >>= 63\n\t%0 += -1" : "+r"(__to)); __to; }))
/* Form the selected nibble with fixed-position arithmetic. Partial scalar
 * stores therefore keep their byte-copy index out of a variable shift. */
#define ARM64_SIM_L_TAG_LANE_FACTOR(BIT, SCALE) \
    ({ __u64 __lf=1ULL+(SCALE)*(BIT); \
       asm volatile("" : "+r"(__lf)); __lf; })
#define ARM64_SIM_L_TAG_LANE_MASK(INDEX) \
    (15ULL * ARM64_SIM_L_TAG_LANE_FACTOR((((__u64)(INDEX))&1ULL), 15ULL) * \
     ARM64_SIM_L_TAG_LANE_FACTOR(((((__u64)(INDEX))>>1)&1ULL), 255ULL) * \
     ARM64_SIM_L_TAG_LANE_FACTOR(((((__u64)(INDEX))>>2)&1ULL), 65535ULL) * \
     ARM64_SIM_L_TAG_LANE_FACTOR(((((__u64)(INDEX))>>3)&1ULL), 4294967295ULL))
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) \
    do { __u64 __ti=(INDEX); \
         __u64 __t9=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 9ULL); \
         __u64 __tr=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 24ULL) | __t9; \
         __u32 __ts=((__ti & 15U)*4U) & (__u32)~__tr; \
         __u64 __tn=((2ULL+(__ti>>4)) & ~__tr) | (__t9 & 1ULL); \
         __u64 __tb=(__u64)(__u8)(TAG)<<__ts; \
         __u64 __tc=ARM64_SIM_L_TAG_LANE_MASK(__ti & ~__tr); \
         if (__builtin_constant_p(__tn) && \
             __tn < ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8U) { \
             volatile arm64_sim_tag_word *__tp=(arm64_sim_tag_word *)(void *)&__a64_stack_tag[__tn*8U]; \
             __u64 __tv=*__tp; \
             *__tp=(__tv & ~__tc) | __tb; \
         } else { \
         _Pragma("unroll") \
         for (__u32 __tw=0; __tw<ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8U; ++__tw) { \
             __u64 __tm=ARM64_SIM_L_TAG_ZERO_MASK(__tn ^ __tw); \
             volatile arm64_sim_tag_word *__tp=(arm64_sim_tag_word *)(void *)&__a64_stack_tag[__tw*8U]; \
             __u64 __tv=*__tp; \
             *__tp=(__tv & ~(__tc&__tm)) | (__tb&__tm); \
         } \
         } \
    } while (0)

#undef ARM64_SIM_L_TAG_ZERO_MASK
#define ARM64_SIM_L_TAG_ZERO_MASK(V) ((__u64)(V)==0?~0ULL:0ULL)
int main(void) {
 __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(400U)] __attribute__((aligned(8)))={0};
 __u8 expected[50]={0}; unsigned steps=0;
 for(unsigned round=0;round<64;round++) for(unsigned i=0;i<50;i++) for(unsigned tag=0;tag<16;tag++) {
  unsigned at=(i+round*7U)%50U; ARM64_SIM_L_TAG_SET(at,tag); expected[at]=tag;
  for(unsigned j=0;j<50;j++) { __u8 got; ARM64_SIM_L_TAG_GET_INTO(got,j); if(got!=expected[j]) return 1; }
  steps++;
 }
 printf("updates=%u sibling_checks=%u storage_bytes=%zu\n",steps,steps*50U,sizeof(__a64_stack_tag));
 return 0;
}
