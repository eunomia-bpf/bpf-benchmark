#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t __u8;
typedef uint32_t __u32;
typedef uint64_t __u64;
typedef int64_t __s64;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_STACK_BYTES 16U
#define KPROG_X86_STACK_WORDS(N) (((N)+7U)/8U)
#ifndef TEST_ARRAY_LAYOUT
#define X86_SIM_STACK_VALUE_WORDS(OP) OP(0) OP(1)
#endif
#define X86_SIM_TAG_SCALAR 0U
#define X86_WIDTH_8 1U
#define X86_WIDTH_16 2U
#define X86_WIDTH_32 4U
#define X86_WIDTH_64 8U
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() sp
#define X86_SIM_L_SCALAR_WORD_PRESENT(I) ((I)==selected)
#include "kprog/verifier_range_shaping.h"


static uint64_t oldword;
#define X86_SIM_L_SOURCE_SCALAR_WORD() known
#define X86_SIM_L_STACK_READ_OWNED(OFF,WIDTH) oldword
#define X86_SIM_L_STACK_SCALAR_CANONICALIZE(INDEX, WIDTH, SCALAR) \
    do { __u64 __x86_canon_at=(INDEX), __x86_canon_width=X86_SIM_L_EFFECTIVE_WIDTH(WIDTH); \
         __u64 __x86_canon_base=__x86_canon_at & ~7ULL; \
         if (X86_SIM_L_SOURCE_SCALAR_WORD() && (SCALAR) && \
             __x86_canon_width>=1U && __x86_canon_width<=4U && \
             (__x86_canon_at & 7U)+__x86_canon_width<=8U && \
             (__s64)__x86_canon_base-(__s64)X86_SIM_STACK_BYTES>=X86_SIM_L_STACK_SP()) { \
             __u64 __x86_canon_bits=X86_SIM_L_STACK_READ_OWNED( \
                 (__s64)__x86_canon_base-(__s64)X86_SIM_STACK_BYTES, X86_WIDTH_64); \
             X86_SIM_L_STACK_VALUES_SAVE(__x86_canon_base, X86_WIDTH_64, \
                 (void *)(long)__x86_canon_bits, X86_SIM_TAG_SCALAR); \
         } } while (0)


int main(void) {
 unsigned cases=0;
 const unsigned widths[]={1,2,4,8};
 for(unsigned known=0;known<2;known++) for(unsigned scalar=0;scalar<2;scalar++)
 for(unsigned tag_index=0;tag_index<3;tag_index++) for(unsigned wi=0;wi<4;wi++)
 for(unsigned at=0;at<16;at++) for(int sp=-16;sp<=0;sp+=4) {
   unsigned tag=tag_index==0?0:tag_index==1?9:6;
   if(known && tag==6) continue;
   unsigned width=widths[wi],selected=at>>3;
   X86_SIM_L_DECLARE_STACK_VALUES();
   oldword=0xfedcba9876543210ULL; uint64_t value=0x11223344aabbccddULL;
   X86_SIM_L_SV_PTR(0)=(void *)(uintptr_t)oldword;X86_SIM_L_SV_PTR(1)=(void *)(uintptr_t)oldword;
   X86_SIM_L_SV_TAG_SET(0,tag);X86_SIM_L_SV_TAG_SET(1,tag);
   X86_SIM_L_STACK_SCALAR_CANONICALIZE(at,width,scalar);
   X86_SIM_L_STACK_SCALAR_PATCH_DECL(at,width,value,scalar);
   X86_SIM_L_STACK_VALUES_ERASE(at,width);
   X86_SIM_L_STACK_SCALAR_PATCH_SAVE();
   unsigned base=at&~7U;
   unsigned valid=scalar && (known || tag==9) && width<=4 && at%8+width<=8 && (int)base-16>=sp;
   uint64_t expected=oldword;
   if(valid) { unsigned char bytes[8];memcpy(bytes,&oldword,8);memcpy(bytes+at%8,&value,width);memcpy(&expected,bytes,8); }
   unsigned actualtag=base?X86_SIM_L_SV_TAG_GET(1):X86_SIM_L_SV_TAG_GET(0);
   uint64_t actual=(uintptr_t)(base?X86_SIM_L_SV_PTR(1):X86_SIM_L_SV_PTR(0));
   if(actualtag!=(valid?9:0) || actual!=(valid?expected:0))return fprintf(stderr,"mismatch %u %u %u %u %u %d\n",known,scalar,tag,width,at,sp),1;
   cases++;
 }
 printf("%u scalar cache byte-preservation and lifetime cases passed\n",cases);
}
