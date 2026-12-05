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

int main(void) {
 unsigned cases=0,selected=0;
 const unsigned widths[]={1,2,4,8};
 for(unsigned tag=0;tag<16;tag++) for(unsigned wi=0;wi<4;wi++)
 for(unsigned index=0;index<18;index++) for(int sp=-16;sp<=0;sp+=4) {
   unsigned width=widths[wi]; selected=index>>3; X86_SIM_L_DECLARE_STACK_VALUES();
   X86_SIM_L_SV_PTR(0)=(void *)(uintptr_t)0x1234567887654321ULL;
   X86_SIM_L_SV_PTR(1)=(void *)(uintptr_t)0xfedcba9876543210ULL;
   X86_SIM_L_SV_TAG_SET(0,tag); X86_SIM_L_SV_TAG_SET(1,tag);
   struct x86_sim_stack_value result;
   X86_SIM_L_STACK_VALUES_READ_INTO(result,index,width);
   unsigned nt=X86_SIM_L_SPILLED_NARROW_TAG(width),et=0;
   uint64_t bits=index<8?0x1234567887654321ULL:0xfedcba9876543210ULL,expected=0;
   if(index<16 && (int)index-16>=sp) {
     if(nt && tag==9 && index%8+width<=8 && (int)(index&~7U)-16>=sp) {
       et=nt;expected=0; unsigned char bytes[8]; memcpy(bytes,&bits,8); memcpy(&expected,bytes+index%8,width);
     } else if(index%8==0 && tag && (nt ? tag==nt : tag<10)) {et=tag;expected=bits;}
   }
   if(result.tag!=et || (uintptr_t)result.pointer!=expected) return fprintf(stderr,"read mismatch %u %u %u %d\n",tag,width,index,sp),1;
   cases++;
 }
 for(unsigned tag=0;tag<16;tag++) for(unsigned wi=0;wi<3;wi++)
 for(unsigned at=0;at<16;at++) for(int sp=-16;sp<=0;sp+=4) for(unsigned scalar=0;scalar<2;scalar++) {
   unsigned width=widths[wi]; selected=at>>3; X86_SIM_L_DECLARE_STACK_VALUES();
   uint64_t oldword=0x1234567887654321ULL, value=0xaabbccdd11223344ULL;
   X86_SIM_L_SV_PTR(0)=(void *)(uintptr_t)oldword;X86_SIM_L_SV_PTR(1)=(void *)(uintptr_t)oldword;
   X86_SIM_L_SV_TAG_SET(0,tag);X86_SIM_L_SV_TAG_SET(1,tag);
   unsigned char native[24]; memset(native,0x55,sizeof(native));
   memcpy(native,&oldword,8);memcpy(native+8,&oldword,8);
   memcpy(native+at,&value,width);
   X86_SIM_L_STACK_SCALAR_PATCH_DECL(at,width,value,scalar);
   X86_SIM_L_STACK_VALUES_ERASE(at,width);
   X86_SIM_L_STACK_SCALAR_PATCH_SAVE();
   unsigned base=at&~7U;unsigned valid=scalar && tag==9 && at%8+width<=8 && (int)base-16>=sp;
   uint64_t expected=oldword; if(at%8+width<=8) { unsigned char bytes[8]; memcpy(bytes,&oldword,8); memcpy(bytes+at%8,&value,width); memcpy(&expected,bytes,8); }
   uint64_t native_word=0; memcpy(&native_word,native+base,8);
   if(valid && native_word!=expected) return 5;
   unsigned actualtag=base?X86_SIM_L_SV_TAG_GET(1):X86_SIM_L_SV_TAG_GET(0);
   uint64_t actual=(uintptr_t)(base?X86_SIM_L_SV_PTR(1):X86_SIM_L_SV_PTR(0));
   if(actualtag!=(valid?9:0) || actual!=(valid?expected:0)) return fprintf(stderr,"patch mismatch %u %u %u %d %u\n",tag,width,at,sp,scalar),1;
   cases++;
 }
 /* Sequential Boolean stores retain both halves of a scalar word. */
 for(unsigned bits=0;bits<16;bits++) {
   int sp=-16; X86_SIM_L_DECLARE_STACK_VALUES();
   X86_SIM_L_STACK_VALUES_SAVE(0,8,(void *)(uintptr_t)0x100000001ULL,0);
   X86_SIM_L_STACK_VALUES_SAVE(8,8,(void *)(uintptr_t)0x100000001ULL,0);
   for(unsigned slot=0;slot<4;slot++) {unsigned at=slot*4,value=(bits>>slot)&1; selected=slot>>1;
     X86_SIM_L_STACK_SCALAR_PATCH_DECL(at,4,value,1);
     X86_SIM_L_STACK_VALUES_ERASE(at,4);X86_SIM_L_STACK_SCALAR_PATCH_SAVE();
   }
   for(unsigned slot=0;slot<4;slot++) {selected=slot>>1; struct x86_sim_stack_value result;
     X86_SIM_L_STACK_VALUES_READ_INTO(result,slot*4,4);
     if(result.tag!=12 || (uintptr_t)result.pointer!=((bits>>slot)&1)) return 3;
   }
   /* Helper writes clear every intersecting representative. */
   X86_SIM_L_STACK_VALUES_ERASE_BYTES(3,10);
   if(X86_SIM_L_SV_TAG_GET(0) || X86_SIM_L_SV_TAG_GET(1)) return 4;
   cases++;
 }
 printf("scalar word value/type/lifetime checks: %u passed\n",cases);return 0;
}
