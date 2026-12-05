#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef uint64_t arm64_sim_tag_word;
#define KPROG_ARM64_STACK_TAG_SLOTS(x) (x)
static uint64_t storage[40];
#define __a64_stack_tag ((uint8_t *)storage)
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) ((KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY) <= 6U ? KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY) : 6U + (KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)-6U+15U)/16U)*8U)
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((arm64_sim_tag_word *)(void *)&__a64_stack_tag[((__u64)(INDEX)<6ULL ? (__u64)(INDEX) : 6ULL+(((__u64)(INDEX)-6ULL)>>4))*8U])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) do { __u64 __ti=(INDEX); __u32 __ts=__ti<6ULL ? 0U : ((__ti-6ULL)&15U)*4U; (OUTPUT)=(__u8)((*ARM64_SIM_L_TAG_WORD_PTR(__ti)>>__ts)&15U); } while (0)
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) do { __u64 __ti=(INDEX); volatile arm64_sim_tag_word *__tp=ARM64_SIM_L_TAG_WORD_PTR(__ti); if (__ti<6ULL) *__tp=(__u64)(__u8)(TAG); else { __u32 __ts=((__ti-6ULL)&15U)*4U; __u64 __tv=*__tp; *__tp=(__tv&~(15ULL<<__ts))|((__u64)(__u8)(TAG)<<__ts); } } while (0)
int main(void) { unsigned long checks=0; unsigned char ref[512];
for(unsigned n=1;n<=512;n++){ memset(storage,0,sizeof(storage));memset(ref,0,sizeof(ref));
assert(ARM64_SIM_TAG_STORAGE_BYTES(n)<=sizeof(storage));
for(unsigned tag=0;tag<16;tag++) for(unsigned i=0;i<n;i++){
ARM64_SIM_L_TAG_SET(i,tag);ref[i]=tag;
for(unsigned j=0;j<n;j++){unsigned out;ARM64_SIM_L_TAG_GET_INTO(out,j);assert(out==ref[j]);checks++;}
}}
printf("%lu actual-macro tag comparisons passed",checks);puts("");}
