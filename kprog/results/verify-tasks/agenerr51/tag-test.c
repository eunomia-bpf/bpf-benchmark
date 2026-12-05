#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef uint64_t arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 288U
#define KPROG_ARM64_STACK_TAG_SLOTS(X) (((__u32)(X)+7U)/8U)
unsigned char __a64_stack_tag[32];
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((arm64_sim_tag_word *)(void *)&__a64_stack_tag[((__u64)(INDEX)>>4)*8U])
#define ARM64_SIM_L_TAG_SET_RAW(INDEX, TAG) do { __u64 __tr_i=(INDEX); volatile arm64_sim_tag_word *__tr_p=ARM64_SIM_L_TAG_WORD_PTR(__tr_i); __u32 __tr_s=(__tr_i&15U)*4U; __u64 __tr_v=*__tr_p; *__tr_p=(__tr_v&~(15ULL<<__tr_s))|((__u64)(__u8)(TAG)<<__tr_s); } while (0)
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) \
    do { __u64 __ti=(INDEX); __u8 __tt=(TAG); \
         if (__builtin_constant_p(__ti) || \
             __ti >= KPROG_ARM64_STACK_TAG_SLOTS(ARM64_SIM_STACK_BYTES)) { \
             ARM64_SIM_L_TAG_SET_RAW(__ti, __tt); \
         } else { \
             _Pragma("clang loop unroll(full)") \
             for (__u64 __tc=0; __tc<KPROG_ARM64_STACK_TAG_SLOTS(ARM64_SIM_STACK_BYTES); ++__tc) \
                 if (__ti==__tc) ARM64_SIM_L_TAG_SET_RAW(__tc, __tt); \
         } \
    } while (0)

int main(void) { unsigned long count=0; uint64_t seed=137; for(unsigned trial=0;trial<100;trial++) for(unsigned i=0;i<37;i++) for(unsigned tag=0;tag<16;tag++) { uint64_t expected[4]; for(unsigned w=0;w<4;w++){seed=seed*6364136223846793005ULL+1;expected[w]=seed;} memcpy(__a64_stack_tag,expected,32); unsigned shift=(i&15)*4; expected[i>>4]=(expected[i>>4]&~(15ULL<<shift))|((uint64_t)tag<<shift); unsigned evaluated=0; ARM64_SIM_L_TAG_SET((evaluated++,i),tag); if(evaluated!=1 || memcmp(__a64_stack_tag,expected,32)) return 1; count++; } printf("tag update equivalence: %lu cases passed\n",count); return 0; }
