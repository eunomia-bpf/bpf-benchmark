#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef uint64_t arm64_sim_tag_word;
#define KPROG_ARM64_STACK_TAG_SLOTS(C) ((C)/8)
#ifndef TEST_CAPACITY
#define TEST_CAPACITY 512
#endif
#define ARM64_SIM_STACK_BYTES TEST_CAPACITY
static unsigned char __a64_stack_tag[1024] __attribute__((aligned(8)));
#define ARM64_SIM_L_TAG_EXTRA_WORD(CAPACITY) (2U+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)+7U)/8U)
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) ((ARM64_SIM_L_TAG_EXTRA_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>20U))*8U)
#define ARM64_SIM_L_TAG_WORD_NUMBER(INDEX) ((__u64)(INDEX)==24ULL ? 0ULL : (__u64)(INDEX)==9ULL ? 1ULL : ((__u64)(INDEX)>>2)==5ULL ? ARM64_SIM_L_TAG_EXTRA_WORD(ARM64_SIM_STACK_BYTES) : 2ULL+((__u64)(INDEX)>>3))
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((arm64_sim_tag_word *)(void *)&__a64_stack_tag[ARM64_SIM_L_TAG_WORD_NUMBER(INDEX)*8U])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) do { __u64 __ti=(INDEX); __u32 __ts=(__ti==24ULL || __ti==9ULL) ? 0U : (__ti & ((__ti>>3)==2ULL ? 3U : 7U))*4U; (OUTPUT)=(__u8)((*ARM64_SIM_L_TAG_WORD_PTR(__ti)>>__ts)&15U); } while (0)
/* Constant tag-word indexes use one fixed access. Dynamic indexes select
 * one fixed-offset word before reading it; unrelated words are untouched.
 * Each update preserves every sibling nibble, including the return tag. */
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
     ARM64_SIM_L_TAG_LANE_FACTOR(((((__u64)(INDEX))>>2)&1ULL), 65535ULL))
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) \
    do { __u64 __ti=(INDEX); \
         __u64 __t9=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 9ULL); \
         __u64 __tr=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 24ULL) | __t9; \
         __u64 __tg=ARM64_SIM_L_TAG_ZERO_MASK((__ti>>3) ^ 2ULL); \
         __u64 __tl=(__ti & 7ULL) & ~(__tg & 4ULL) & ~__tr; \
         __u32 __ts=__tl*4U; \
         __u64 __tf=ARM64_SIM_L_TAG_ZERO_MASK((__ti>>2) ^ 5ULL); \
         __u64 __tn=(((2ULL+(__ti>>3)) & ~__tf) | \
             (ARM64_SIM_L_TAG_EXTRA_WORD(ARM64_SIM_STACK_BYTES) & __tf)) & ~__tr; \
         __tn |= __t9 & 1ULL; \
         __u64 __tb=(__u64)(__u8)(TAG)<<__ts; \
         __u64 __tc=ARM64_SIM_L_TAG_LANE_MASK(__tl); \
         if (__builtin_constant_p(__tn) && \
             __tn < ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8U) { \
             volatile arm64_sim_tag_word *__tp=(arm64_sim_tag_word *)(void *)&__a64_stack_tag[__tn*8U]; \
             __u64 __tv=*__tp; \
             *__tp=(__tv & ~__tc) | __tb; \
         } else { \
         _Pragma("unroll") \
         for (__u32 __tw=0; __tw<ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8U; ++__tw) { \
             __u64 __tm=ARM64_SIM_L_TAG_ZERO_MASK(__tn ^ (__u64)__tw); \
             volatile arm64_sim_tag_word *__tp=(arm64_sim_tag_word *)(void *)&__a64_stack_tag[__tw*8U]; \
             __u64 __tv=*__tp; \
             *__tp=(__tv & ~(__tc & __tm)) | (__tb & __tm); \
         } \
         } \
    } while (0)

#undef ARM64_SIM_L_TAG_ZERO_MASK
#define ARM64_SIM_L_TAG_ZERO_MASK(V) ((V)==0?~0ULL:0ULL)
int main(void) {
 unsigned long cases=0; uint64_t initial[128],expected[128];
 for(unsigned i=0;i<128;i++)initial[i]=0x123456789abcdef0ULL ^ (0x1111111111111111ULL*i);
 for(unsigned idx=0;idx<1024;idx++)for(unsigned tag=0;tag<16;tag++){
 memcpy(__a64_stack_tag,initial,sizeof initial);memcpy(expected,initial,sizeof initial);
 unsigned word=idx==24?0:idx==9?1:(idx/4==5?ARM64_SIM_L_TAG_EXTRA_WORD(ARM64_SIM_STACK_BYTES):2+idx/8);
 unsigned lane=(idx==24||idx==9)?0:(idx&((idx/8==2)?3:7));
 if(word<ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)/8) expected[word]=(expected[word]&~(15ULL<<(lane*4)))|((uint64_t)tag<<(lane*4));
 ARM64_SIM_L_TAG_SET(idx,tag);
 if(memcmp(expected,__a64_stack_tag,sizeof expected)){fprintf(stderr,"index=%u tag=%u\n",idx,tag);return 1;}
 cases++;
 }
 printf("passed %lu packed-tag updates, all sibling words preserved\n",cases);return 0;
}
