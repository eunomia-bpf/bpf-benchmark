#include <stdint.h>
#include <stdio.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64; typedef int64_t __s64;
#include "x86_mem_aux.h"
#include "x86_mem_index.h"
#define X86_MEM_AUX_SCALE_LOG2 KPROG_X86_MEM_AUX_SCALE_LOG2
#include "x86_mem_offset.h"
static __s64 displacement(__u32 aux, __u64 rax) {
 return KPROG_X86_MEM_OFFSET(aux,32,rax,KPROG_X86_MEM_INDEX_PRESENT(KPROG_X86_MEM_AUX_INDEX(aux)));
}
int main(void) {
 __u32 absent=KPROG_X86_MEM_AUX(KPROG_X86_MEM_AUX_INDEX_NONE,0,0,0);
 const __u64 counts[]={0,8,264};
 for (unsigned i=0;i<3;i++) if(displacement(absent,counts[i])!=32) return 1;
 if(displacement(0,264)!=296) return 2;
 printf("{\"cases\":3,\"old_arena_offset\":%lld,\"new_arena_offset\":%lld,\"passed\":true}\n",(long long)displacement(0,264),(long long)displacement(absent,264));
 return 0;
}
