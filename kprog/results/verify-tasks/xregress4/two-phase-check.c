#include <stdint.h>
#include <stdio.h>
typedef uint32_t __u32;
typedef uint64_t __u64;
#define X86_SIM_L_SV_TAGWORDS 3
#define X86_SIM_L_SV_TAGWORD(K) words[K]
#define X86_SIM_STACK_VALUE_WORDS 1
#define X86_SIM_L_NIBBLE_GET(W,I) (((W) >> (((I)&15U)*4U)) & 15U)
/* Materialize unresolved tags across a fused copy and retain each nibble
 * that specialization already knows, including mixed constant/dynamic words. */
#ifdef X86_SIM_STACK_VALUE_WORDS
#define X86_SIM_L_COPY_TAG_STORAGE() \
    do { \
        __u64 __x86_tag_mask[X86_SIM_L_SV_TAGWORDS] = {0}; \
        __u64 __x86_tag_bits[X86_SIM_L_SV_TAGWORDS] = {0}; \
        _Pragma("unroll") \
        for (__u32 __x86_tag_word = 0; __x86_tag_word < X86_SIM_L_SV_TAGWORDS; ++__x86_tag_word) { \
            _Pragma("unroll") \
            for (__u32 __x86_tag_nibble = 0; __x86_tag_nibble < 16; ++__x86_tag_nibble) \
                if (__builtin_constant_p(X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD(__x86_tag_word), __x86_tag_nibble))) { \
                    __x86_tag_mask[__x86_tag_word] |= 15ULL << (__x86_tag_nibble * 4); \
                    __x86_tag_bits[__x86_tag_word] |= (__u64)X86_SIM_L_NIBBLE_GET(X86_SIM_L_SV_TAGWORD(__x86_tag_word), __x86_tag_nibble) << (__x86_tag_nibble * 4); \
                } \
        } \
        _Pragma("unroll") \
        for (__u32 __x86_tag_word = 0; __x86_tag_word < X86_SIM_L_SV_TAGWORDS; ++__x86_tag_word) \
            if (__x86_tag_mask[__x86_tag_word] != ~0ULL) \
                asm volatile("" : "+m"(X86_SIM_L_SV_TAGWORD(__x86_tag_word))); \
        _Pragma("unroll") \
        for (__u32 __x86_tag_word = 0; __x86_tag_word < X86_SIM_L_SV_TAGWORDS; ++__x86_tag_word) \
            if (__x86_tag_mask[__x86_tag_word]) \
                X86_SIM_L_SV_TAGWORD(__x86_tag_word) = \
                    (X86_SIM_L_SV_TAGWORD(__x86_tag_word) & ~__x86_tag_mask[__x86_tag_word]) | __x86_tag_bits[__x86_tag_word]; \
    } while (0)
#else
#define X86_SIM_L_COPY_TAG_STORAGE() do { } while (0)
#endif
static __attribute__((always_inline)) inline void keep(__u64 words[3]) { X86_SIM_L_COPY_TAG_STORAGE(); }
__u64 constant(void) { __u64 words[3]={17,23,42}; keep(words); return words[0]+words[1]+words[2]; }
__u64 mixed(__u64 input) { __u64 words[3]={(input & ~255ULL) | 146, 23, 42}; keep(words); return words[0]&255; }
int main(void) {
 __u64 state=0x218a0e5578badULL;
 for (int n=0;n<8192;n++) {
  __u64 words[3], before[3];
  for (int i=0;i<3;i++) { state^=state<<13;state^=state>>7;state^=state<<17;words[i]=before[i]=state; }
  keep(words);
  for(int i=0;i<3;i++) if(words[i]!=before[i]) return 1;
 }
 if(constant()!=82) return 2;
 puts("8192 dynamic tag-word triples and one constant case preserved");
}
