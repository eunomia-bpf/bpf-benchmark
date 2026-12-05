#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef uint64_t arm64_sim_tag_word;
static uint64_t cells[32];
#define ARM64_SIM_L_TAG_WORD_PTR(I) (&cells[(I)<25?(I):25+(((I)-25)>>4)])
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) do { __u64 __ti=(INDEX); volatile arm64_sim_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(__ti); if (__ti<25ULL) { *__tp=(__u8)(TAG); } else { __u32 __ts=((__ti-25ULL)&15U)*4U; __u64 __tv=*__tp; *__tp=(__tv&~(15ULL<<__ts))|((__u64)(__u8)(TAG)<<__ts); } } while (0)
int main(void) {
 unsigned checks=0;
 for(unsigned i=0;i<89;i++) for(unsigned tag=0;tag<16;tag++) {
   unsigned slot=i<25?i:25+((i-25)>>4), shift=i<25?0:((i-25)&15)*4;
   for(unsigned seed=0;seed<257;seed++) {
     uint64_t old=i<25?seed%16:0x9e3779b97f4a7c15ULL*seed;
     cells[slot]=old;
     uint64_t expected=(old&~(15ULL<<shift))|((uint64_t)tag<<shift);
     ARM64_SIM_L_TAG_SET(i,tag);
     assert(cells[slot]==expected);
     if(i<25) assert((cells[slot]>>4)==0);
     checks++;
   }
 }
 printf("%u tag updates preserve low-slot zero upper bits and packed neighbours",checks); puts("");
}
