#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef __u64 arm64_sim_tag_word;
#define ARM64_SIM_STACK_BYTES 512
#define KPROG_ARM64_STACK_TAG_SLOTS(C) ((C)/8)
static __u8 __a64_stack_tag[40] __attribute__((aligned(8)));
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) ((1U+(KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)+15U)/16U)*8U)
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((arm64_sim_tag_word *)(void *)&__a64_stack_tag[((__u64)(INDEX)==24ULL ? 0ULL : 1ULL+((__u64)(INDEX)>>4))*8U])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) do { __u64 __ti=(INDEX); __u32 __ts=__ti==24ULL ? 0U : (__ti&15U)*4U; (OUTPUT)=(__u8)((*ARM64_SIM_L_TAG_WORD_PTR(__ti)>>__ts)&15U); } while (0)
/* Fixed tag-word accesses keep byte-store offsets out of local pointer
 * selection. The zero mask selects exactly the original destination word;
 * all other words retain every bit, including the independent return tag. */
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
         if (__builtin_constant_p(INDEX)) { \
             volatile arm64_sim_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(__ti); \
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
static void fixed(unsigned i,unsigned tag) { switch(i) {
case 0: ARM64_SIM_L_TAG_SET(0U, tag); break;
case 1: ARM64_SIM_L_TAG_SET(1U, tag); break;
case 2: ARM64_SIM_L_TAG_SET(2U, tag); break;
case 3: ARM64_SIM_L_TAG_SET(3U, tag); break;
case 4: ARM64_SIM_L_TAG_SET(4U, tag); break;
case 5: ARM64_SIM_L_TAG_SET(5U, tag); break;
case 6: ARM64_SIM_L_TAG_SET(6U, tag); break;
case 7: ARM64_SIM_L_TAG_SET(7U, tag); break;
case 8: ARM64_SIM_L_TAG_SET(8U, tag); break;
case 9: ARM64_SIM_L_TAG_SET(9U, tag); break;
case 10: ARM64_SIM_L_TAG_SET(10U, tag); break;
case 11: ARM64_SIM_L_TAG_SET(11U, tag); break;
case 12: ARM64_SIM_L_TAG_SET(12U, tag); break;
case 13: ARM64_SIM_L_TAG_SET(13U, tag); break;
case 14: ARM64_SIM_L_TAG_SET(14U, tag); break;
case 15: ARM64_SIM_L_TAG_SET(15U, tag); break;
case 16: ARM64_SIM_L_TAG_SET(16U, tag); break;
case 17: ARM64_SIM_L_TAG_SET(17U, tag); break;
case 18: ARM64_SIM_L_TAG_SET(18U, tag); break;
case 19: ARM64_SIM_L_TAG_SET(19U, tag); break;
case 20: ARM64_SIM_L_TAG_SET(20U, tag); break;
case 21: ARM64_SIM_L_TAG_SET(21U, tag); break;
case 22: ARM64_SIM_L_TAG_SET(22U, tag); break;
case 23: ARM64_SIM_L_TAG_SET(23U, tag); break;
case 24: ARM64_SIM_L_TAG_SET(24U, tag); break;
case 25: ARM64_SIM_L_TAG_SET(25U, tag); break;
case 26: ARM64_SIM_L_TAG_SET(26U, tag); break;
case 27: ARM64_SIM_L_TAG_SET(27U, tag); break;
case 28: ARM64_SIM_L_TAG_SET(28U, tag); break;
case 29: ARM64_SIM_L_TAG_SET(29U, tag); break;
case 30: ARM64_SIM_L_TAG_SET(30U, tag); break;
case 31: ARM64_SIM_L_TAG_SET(31U, tag); break;
case 32: ARM64_SIM_L_TAG_SET(32U, tag); break;
case 33: ARM64_SIM_L_TAG_SET(33U, tag); break;
case 34: ARM64_SIM_L_TAG_SET(34U, tag); break;
case 35: ARM64_SIM_L_TAG_SET(35U, tag); break;
case 36: ARM64_SIM_L_TAG_SET(36U, tag); break;
case 37: ARM64_SIM_L_TAG_SET(37U, tag); break;
case 38: ARM64_SIM_L_TAG_SET(38U, tag); break;
case 39: ARM64_SIM_L_TAG_SET(39U, tag); break;
case 40: ARM64_SIM_L_TAG_SET(40U, tag); break;
case 41: ARM64_SIM_L_TAG_SET(41U, tag); break;
case 42: ARM64_SIM_L_TAG_SET(42U, tag); break;
case 43: ARM64_SIM_L_TAG_SET(43U, tag); break;
case 44: ARM64_SIM_L_TAG_SET(44U, tag); break;
case 45: ARM64_SIM_L_TAG_SET(45U, tag); break;
case 46: ARM64_SIM_L_TAG_SET(46U, tag); break;
case 47: ARM64_SIM_L_TAG_SET(47U, tag); break;
case 48: ARM64_SIM_L_TAG_SET(48U, tag); break;
case 49: ARM64_SIM_L_TAG_SET(49U, tag); break;
case 50: ARM64_SIM_L_TAG_SET(50U, tag); break;
case 51: ARM64_SIM_L_TAG_SET(51U, tag); break;
case 52: ARM64_SIM_L_TAG_SET(52U, tag); break;
case 53: ARM64_SIM_L_TAG_SET(53U, tag); break;
case 54: ARM64_SIM_L_TAG_SET(54U, tag); break;
case 55: ARM64_SIM_L_TAG_SET(55U, tag); break;
case 56: ARM64_SIM_L_TAG_SET(56U, tag); break;
case 57: ARM64_SIM_L_TAG_SET(57U, tag); break;
case 58: ARM64_SIM_L_TAG_SET(58U, tag); break;
case 59: ARM64_SIM_L_TAG_SET(59U, tag); break;
case 60: ARM64_SIM_L_TAG_SET(60U, tag); break;
case 61: ARM64_SIM_L_TAG_SET(61U, tag); break;
case 62: ARM64_SIM_L_TAG_SET(62U, tag); break;
case 63: ARM64_SIM_L_TAG_SET(63U, tag); break;
} }
static __attribute__((noinline)) void dynamic(unsigned i,unsigned tag) { ARM64_SIM_L_TAG_SET(i,tag); }
int main(void) { unsigned count=0; for(unsigned i=0;i<64;i++) for(unsigned tag=0;tag<256;tag++) for(unsigned seed=0;seed<4;seed++) {
 __u64 expected[5],original[5]; for(unsigned w=0;w<5;w++) original[w]=0xa5b678d9ec01234fULL*(seed+w+1);
 memcpy(expected,original,40); unsigned word=i==24?0:1+(i>>4),shift=i==24?0:(i&15)*4;
 expected[word]=(expected[word]&~(15ULL<<shift))|((__u64)(__u8)tag<<shift);
 memcpy(__a64_stack_tag,original,40);fixed(i,tag);assert(memcmp(expected,__a64_stack_tag,40)==0);
 memcpy(__a64_stack_tag,original,40);dynamic(i,tag);assert(memcmp(expected,__a64_stack_tag,40)==0);count+=2;
 } printf("%u complete metadata-state comparisons passed\n",count); }
