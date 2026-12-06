#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint8_t __u8;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_BYTES 16U
#define X86_SIM_STACK_VALUE_WORDS(M) M(0) M(1)
#define X86_WIDTH_8 1U
#define X86_WIDTH_16 2U
#define X86_WIDTH_32 4U
#define X86_WIDTH_64 8U
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (-16LL)
#define KPROG_X86_STACK_WORDS(B) (((B)+7U)/8U)
#include "/var/tmp/kprog-worktrees/kprog-xtetlimit59/kprog/verifier_range_shaping.h"
static unsigned char bytes[16];static unsigned reads;
static __u64 raw(__s64 off){__u64 n;memcpy(&n,bytes+off+16,8);++reads;return n;}
#define X86_SIM_L_STACK_READ_OWNED(O,W) raw(O)
#define X86_SIM_L_SOURCE_SCALAR_WORD() 1
#define X86_SIM_L_STACK_SCALAR_CANONICALIZE(INDEX, WIDTH, SCALAR) \
    do { __u64 __x86_canon_at=(INDEX), __x86_canon_width=X86_SIM_L_EFFECTIVE_WIDTH(WIDTH); \
         __u64 __x86_canon_base=__x86_canon_at & ~7ULL; \
         if (X86_SIM_L_SOURCE_SCALAR_WORD() && (SCALAR) && \
             __x86_canon_width>=1U && __x86_canon_width<=4U && \
             (__x86_canon_at & 7U)+__x86_canon_width<=8U && \
             (__s64)__x86_canon_base-(__s64)X86_SIM_STACK_BYTES>=X86_SIM_L_STACK_SP()) { \
             struct x86_sim_stack_value __x86_canon_saved = \
                 X86_SIM_L_STACK_VALUES_READ(__x86_canon_base, X86_WIDTH_64); \
             __u64 __x86_canon_bits; \
             if (__x86_canon_saved.tag == X86_SIM_TAG_SPILLED_SCALAR) \
                 __x86_canon_bits = (__u64)(long)__x86_canon_saved.pointer; \
             else __x86_canon_bits=X86_SIM_L_STACK_READ_OWNED( \
                 (__s64)__x86_canon_base-(__s64)X86_SIM_STACK_BYTES, X86_WIDTH_64); \
             X86_SIM_L_STACK_VALUES_SAVE(__x86_canon_base, X86_WIDTH_64, \
                 (void *)(long)__x86_canon_bits, X86_SIM_TAG_SCALAR); \
         } } while (0)
static uint64_t seed=0x718a3d9b;
static uint64_t next(void){seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;return seed;}
int main(void){unsigned cases=0;
for(unsigned round=0;round<100;round++)for(unsigned w=1;w<=4;w*=2)for(unsigned off=0;off+w<=8;off++)for(unsigned tag=0;tag<=12;tag++){
 X86_SIM_L_DECLARE_STACK_VALUES();uint64_t old=next(),value=next(),expected=old;memcpy(bytes,&old,8);
 X86_SIM_L_SV_PTR(0)=(void*)(uintptr_t)(tag==9?old:next());X86_SIM_L_SV_TAG_SET(0,tag);reads=0;
 X86_SIM_L_STACK_SCALAR_CANONICALIZE(off,w,1);
 assert(reads==(tag==9?0:1));
 X86_SIM_L_STACK_SCALAR_PATCH_DECL(off,w,value,1);
 X86_SIM_L_STACK_VALUES_ERASE(off,w);
 memcpy(bytes+off,&value,w);memcpy((unsigned char*)&expected+off,&value,w);
 X86_SIM_L_STACK_SCALAR_PATCH_SAVE();
 struct x86_sim_stack_value out=X86_SIM_L_STACK_VALUES_READ(0,8);
 assert(out.tag==9 && (uint64_t)(uintptr_t)out.pointer==expected);assert(!memcmp(bytes,&expected,8));++cases;
}
printf("%u scalar cache and partial-store equivalence cases passed\n",cases);}
