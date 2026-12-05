#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef uint16_t __u16; typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef uint64_t arm64_sim_tag_word;
#define KPROG_ARM64_STACK_TAG_SLOTS(x) (x)
static uint64_t storage[40];
#define __a64_stack_tag ((uint8_t *)storage)
#define ARM64_SIM_TAG_STORAGE_BYTES(CAPACITY) (((KPROG_ARM64_STACK_TAG_SLOTS(CAPACITY)+15U)/16U)*8U)
#define ARM64_SIM_L_TAG_WORD_PTR(INDEX) ((__u16 *)(void *)&__a64_stack_tag[((__u64)(INDEX)>>2)*2U])
#define ARM64_SIM_L_TAG_GET_INTO(OUTPUT, INDEX) do { __u64 __ti=(INDEX); __u32 __ts=(__ti&3U)*4U; (OUTPUT)=(__u8)((*ARM64_SIM_L_TAG_WORD_PTR(__ti)>>__ts)&15U); } while (0)
#define ARM64_SIM_L_TAG_SET(INDEX, TAG) do { __u64 __ti=(INDEX); volatile __u16 *__tp=ARM64_SIM_L_TAG_WORD_PTR(__ti); __u32 __ts=(__ti&3U)*4U; __u16 __tv=*__tp; *__tp=(__u16)((__tv&~(15U<<__ts))|((__u32)(__u8)(TAG)<<__ts)); } while (0)
int main(void) { unsigned long checks=0; unsigned char ref[512];
for(unsigned n=1;n<=512;n++){ memset(storage,0,sizeof(storage));memset(ref,0,sizeof(ref));
assert(ARM64_SIM_TAG_STORAGE_BYTES(n)<=sizeof(storage));
for(unsigned tag=0;tag<16;tag++) for(unsigned i=0;i<n;i++){
ARM64_SIM_L_TAG_SET(i,tag);ref[i]=tag;
for(unsigned j=0;j<n;j++){unsigned out;ARM64_SIM_L_TAG_GET_INTO(out,j);assert(out==ref[j]);checks++;}
}}
printf("%lu actual-macro tag comparisons passed",checks);puts("");}
