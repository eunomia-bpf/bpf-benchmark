#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef uint64_t arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 4096
#define ARM64_SIM_TAG_STORAGE_BYTES(C) ((1U+((C)/8U+15U)/16U)*8U)
static __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)] __attribute__((aligned(8)));
#define ARM64_SIM_L_TAG_ZERO_MASK(VALUE) \
    (__builtin_constant_p(VALUE) ? \
     ((((__u64)(VALUE) | (0ULL - (__u64)(VALUE))) >> 63) - 1ULL) : \
     ({ __u64 __tz=(VALUE); __u64 __to=__tz | (0ULL-__tz); \
        asm volatile("" : "+r"(__to)); (__to>>63)-1ULL; }))
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) \
    do { __u64 __ti=(INDEX); \
         __u64 __tr=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 24ULL); \
         __u32 __ts=((__ti & 15U)*4U) & (__u32)~__tr; \
         __u64 __tn=(1ULL+(__ti>>4)) & ~__tr; \
         __u64 __tb=(__u64)(__u8)(TAG)<<__ts; \
         _Pragma("unroll") \
         for (__u32 __tw=0; __tw<ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8U; ++__tw) { \
             __u64 __tm=ARM64_SIM_L_TAG_ZERO_MASK(__tn ^ __tw); \
             volatile arm64_sim_tag_word *__tp=(arm64_sim_tag_word *)(void *)&__a64_stack_tag[__tw*8U]; \
             __u64 __tv=*__tp; \
             *__tp=(__tv & ~((15ULL<<__ts)&__tm)) | (__tb&__tm); \
         } \
    } while (0)

int main(void) {
unsigned long checks=0;
for (unsigned i=0;i<512;i++) for (unsigned t=0;t<16;t++) {
 uint64_t expected[33];
 for(unsigned j=0;j<33;j++) expected[j]=((uint64_t *)__a64_stack_tag)[j]=0x123456789abcdef0ULL^(j*0xabcdef0123456789ULL);
 unsigned w=i==24?0:1+(i>>4), shift=i==24?0:(i&15)*4;
 expected[w]=(expected[w]&~(15ULL<<shift))|((uint64_t)t<<shift);
 ARM64_SIM_L_TAG_SET(i,t);
 for(unsigned j=0;j<33;j++) { assert(expected[j]==((uint64_t *)__a64_stack_tag)[j]);checks++; }
}
printf("exact tag-word comparisons: %lu\n",checks);return 0;
}
