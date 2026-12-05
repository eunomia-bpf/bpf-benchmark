typedef unsigned long long __u64; typedef unsigned int __u32; typedef unsigned char __u8; typedef __u64 arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 256
#define ARM64_SIM_TAG_STORAGE_BYTES(C) ((1U+((C)/8U+15U)/16U)*8U)
static __u8 __a64_stack_tag[24] __attribute__((aligned(8)));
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

__u64 tag_update(__u64 index, __u8 tag) { ARM64_SIM_L_TAG_SET(index,tag); return ((__u64 *)__a64_stack_tag)[0]; }
