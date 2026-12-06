#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef __u64 arm64_sim_tag_word;
#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((C)+7U)/8U)
#ifndef ARM64_SIM_STACK_BYTES
#define ARM64_SIM_STACK_BYTES 256U
#endif
#define ARM64_SIM_L_TAG_EXTRA_WORD(CAPACITY) (2U+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)+7U)/8U)
#define ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(CAPACITY) (ARM64_SIM_L_TAG_EXTRA_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>20U))
#define ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(CAPACITY) (ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>4U))
#define ARM64_SIM_L_TAG_SAVED_LINK_WORD(CAPACITY) (ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>5U))
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) ((ARM64_SIM_L_TAG_SAVED_LINK_WORD(CAPACITY)+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)>22U))*8U)
#define ARM64_SIM_L_TAG_WORD_NUMBER(INDEX) ((__u64)(INDEX)==24ULL ? 0ULL : (__u64)(INDEX)==9ULL ? 1ULL : (__u64)(INDEX)==4ULL ? ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(ARM64_SIM_STACK_BYTES) : (__u64)(INDEX)==5ULL ? ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(ARM64_SIM_STACK_BYTES) : (__u64)(INDEX)==22ULL ? ARM64_SIM_L_TAG_SAVED_LINK_WORD(ARM64_SIM_STACK_BYTES) : ((__u64)(INDEX)>>2)==5ULL ? ARM64_SIM_L_TAG_EXTRA_WORD(ARM64_SIM_STACK_BYTES) : 2ULL+((__u64)(INDEX)>>3))
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((arm64_sim_tag_word *)(void *)&__a64_stack_tag[ARM64_SIM_L_TAG_WORD_NUMBER(INDEX)*8U])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) do { __u64 __ti=(INDEX); __u32 __ts=(__ti==24ULL || __ti==9ULL || __ti==4ULL || __ti==5ULL || __ti==22ULL) ? 0U : (__ti & ((__ti>>3)==2ULL ? 3U : 7U))*4U; (OUTPUT)=(__u8)((*ARM64_SIM_L_TAG_WORD_PTR(__ti)>>__ts)&15U); } while (0)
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
/* Dispatch the dedicated saved-address, context and link cells from their native slot indexes.
 * Other dynamic tag writes leave that independent cell untouched. */
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) \
    do { __u64 __ti=(INDEX); \
         if (__ti == 4ULL) { \
             volatile arm64_sim_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(4ULL); \
             *__tp=(*__tp & ~15ULL) | (__u64)(__u8)(TAG); \
         } else if (__ti == 5ULL) { \
             volatile arm64_sim_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(5ULL); \
             *__tp=(*__tp & ~15ULL) | (__u64)(__u8)(TAG); \
         } else if (__ti == 22ULL) { \
             volatile arm64_sim_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(22ULL); \
             *__tp=(*__tp & ~15ULL) | (__u64)(__u8)(TAG); \
         } else { \
         __u64 __t9=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 9ULL); \
         __u64 __tr=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 24ULL) | __t9; \
         __u64 __tg=ARM64_SIM_L_TAG_ZERO_MASK((__ti>>3) ^ 2ULL); \
         __u64 __ta=ARM64_SIM_L_TAG_ZERO_MASK(__ti ^ 4ULL); \
         __u64 __tl=(__ti & 7ULL) & ~(__tg & 4ULL) & ~__tr & ~__ta; \
         __u32 __ts=__tl*4U; \
         __u64 __tf=ARM64_SIM_L_TAG_ZERO_MASK((__ti>>2) ^ 5ULL); \
         __u64 __tn=(((2ULL+(__ti>>3)) & ~__tf) | \
             (ARM64_SIM_L_TAG_EXTRA_WORD(ARM64_SIM_STACK_BYTES) & __tf)) & ~__tr; \
         __tn |= __t9 & 1ULL; \
         __tn=(__tn & ~__ta) | (ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(ARM64_SIM_STACK_BYTES) & __ta); \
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
             if (__tw != ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD(ARM64_SIM_STACK_BYTES) && __tw != ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD(ARM64_SIM_STACK_BYTES) && __tw != ARM64_SIM_L_TAG_SAVED_LINK_WORD(ARM64_SIM_STACK_BYTES) && __tn == __tw) { \
                 volatile arm64_sim_tag_word *__tp=(arm64_sim_tag_word *)(void *)&__a64_stack_tag[__tw*8U]; \
                 __u64 __tv=*__tp; \
                 *__tp=(__tv & ~__tc) | __tb; \
             } \
         } \
         } \
         } \
    } while (0)
/* The host layout test uses the equivalent portable zero mask. */
#undef ARM64_SIM_L_TAG_ZERO_MASK
#define ARM64_SIM_L_TAG_ZERO_MASK(VALUE) ((__u64)(VALUE)==0 ? ~0ULL : 0ULL)
int main(void) {
 __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)] __attribute__((aligned(8)))={0};
 __u8 expected[KPROG_ARM64_STACK_TAG_SLOTS(ARM64_SIM_STACK_BYTES)]={0}; unsigned checks=0;
 for (unsigned k=0;k<KPROG_ARM64_STACK_TAG_SLOTS(ARM64_SIM_STACK_BYTES);k++) for (unsigned tag=0;tag<16;tag++) {
  ARM64_SIM_L_TAG_SET(k, tag); expected[k]=tag;
  for (unsigned j=0;j<KPROG_ARM64_STACK_TAG_SLOTS(ARM64_SIM_STACK_BYTES);j++) { __u8 got; ARM64_SIM_L_TAG_GET_INTO(got,j); if(got!=expected[j]) { printf("mismatch %u %u %u %u %u\n",k,tag,j,got,expected[j]); return 1; } checks++; }
 }
 printf("tag layout/update checks %u; storage bytes %u\n",checks,(unsigned)sizeof(__a64_stack_tag)); return 0;
}
