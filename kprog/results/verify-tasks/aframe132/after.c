typedef unsigned long long __u64;
#define ARM64_SIM_L_TAG_ZERO_MASK(VALUE) \
    (__builtin_constant_p(VALUE) ? \
     ((((__u64)(VALUE) | (0ULL - (__u64)(VALUE))) >> 63) - 1ULL) : \
     ({ __u64 __tz=(VALUE); __u64 __to=__tz | (0ULL-__tz); \
        asm volatile("" : "+r"(__to)); __u64 __tm=(__to>>63)-1ULL; \
        asm volatile("" : "+r"(__tm)); __tm; }))

__u64 sample(__u64 word, __u64 lane, __u64 keep) { __u64 mask=ARM64_SIM_L_TAG_ZERO_MASK(lane^3ULL); return word & ~(keep & mask); }
