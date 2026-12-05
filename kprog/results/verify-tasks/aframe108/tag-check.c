#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
typedef uint64_t arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 256
#define ARM64_SIM_TAG_STORAGE_BYTES(C) 24
#define ARM64_SIM_L_TAG_ZERO_MASK(VALUE) \
    (__builtin_constant_p(VALUE) ? \
     ((((__u64)(VALUE) | (0ULL - (__u64)(VALUE))) >> 63) - 1ULL) : \
     ({ __u64 __tz=(VALUE); __u64 __to=__tz | (0ULL-__tz); \
        asm volatile("" : "+r"(__to)); (__to>>63)-1ULL; }))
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
         __u64 __tr=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 24ULL); \
         __u32 __ts=((__ti & 15U)*4U) & (__u32)~__tr; \
         __u64 __tn=(1ULL+(__ti>>4)) & ~__tr; \
         __u64 __tb=(__u64)(__u8)(TAG)<<__ts; \
         __u64 __tc=ARM64_SIM_L_TAG_LANE_MASK(__ti & ~__tr); \
         _Pragma("unroll") \
         for (__u32 __tw=0; __tw<ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8U; ++__tw) { \
             __u64 __tm=ARM64_SIM_L_TAG_ZERO_MASK(__tn ^ __tw); \
             volatile arm64_sim_tag_word *__tp=(arm64_sim_tag_word *)(void *)&__a64_stack_tag[__tw*8U]; \
             __u64 __tv=*__tp; \
             *__tp=(__tv & ~(__tc&__tm)) | (__tb&__tm); \
         } \
    } while (0)
int main(void) {
  unsigned cases=0;
  for (unsigned idx=0;idx<32;idx++) for(unsigned tag=0;tag<16;tag++) {
    __u64 words[3]={0x0123456789abcdefULL,0xfedcba9876543210ULL,0x13579bdf2468ace0ULL};
    __u64 expected[3]; for(unsigned j=0;j<3;j++)expected[j]=words[j];
    __u8 *__a64_stack_tag=(__u8*)words;
    unsigned word=idx==24?0:1+(idx>>4), shift=idx==24?0:(idx&15)*4;
    expected[word]=(expected[word]&~(15ULL<<shift))|((__u64)tag<<shift);
    ARM64_SIM_L_TAG_SET(idx,tag);
    for(unsigned j=0;j<3;j++)if(words[j]!=expected[j])return 1;
    if(ARM64_SIM_L_TAG_LANE_MASK(idx)!=(15ULL<<((idx&15)*4)))return 2;
    ++cases;
  }
  printf("equivalent tag updates: %u cases\n",cases);return 0;
}
