#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint8_t __u8;
#define X86_SIM_LOCAL_BPF_H
#define X86_SIM_TAG_SCALAR 0U
#define X86_SIM_TAG_STACK 4U
#define X86_WIDTH_64 8
#define X86_WIDTH_32 4
#define X86_WIDTH_16 2
#define X86_WIDTH_8 1
#define X86_SIM_STACK_BYTES 280U
#define KPROG_X86_STACK_WORDS(B) ((B)/8)
#define X86_SIM_STACK_VALUE_WORDS(OP) OP(17) OP(18)
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (sp)
#define X86_SIM_L_STACK_ADD_NATIVE_BASE(V) ((V)+=0x10000000U)
#define X86_SIM_STACK_SPLIT_WORD(I) ((I)==17)
#define X86_SIM_L_MEMORY_TAG(T) (((T)>=1 && (T)<=4) || (T)==6)
#include "verifier_range_shaping.h"
int main(void) {
 X86_SIM_L_DECLARE_STACK_VALUES();
 __s64 sp=-280;
 const __u64 bits[]={0,1,0xff,0x100,0x80000000ULL,0x100000000ULL,0x8000000000000000ULL,~0ULL,0x123456789abcdef0ULL};
 unsigned cases=0;
 for (unsigned repeat=0;repeat<2;repeat++) for(unsigned t=0;t<16;t++) for(unsigned b=0;b<sizeof(bits)/sizeof(bits[0]);b++) {
  void *v=(void *)(long)bits[b];
  X86_SIM_L_SV_PUT(17,v,t);X86_SIM_L_SV_PUT(18,v,t);
  assert(X86_SIM_L_SV_GET(17,t)==X86_SIM_L_SV_GET(18,t));
  assert(X86_SIM_L_MEMORY_TAG(t) ? X86_SIM_L_SV_BITS(17)==0 : X86_SIM_L_SV_PTR(17)==0);
  X86_SIM_L_SV_TAG_SET(17,t);X86_SIM_L_SV_TAG_SET(18,t);
  for(unsigned off=0;off<8;off++) for(unsigned width=1;width<=8;width*=2) {
   struct x86_sim_stack_value x=X86_SIM_L_STACK_VALUES_READ(17*8+off,width);
   struct x86_sim_stack_value y=X86_SIM_L_STACK_VALUES_READ(18*8+off,width);
   assert(x.tag==y.tag && x.pointer==y.pointer);cases++;
  }
  X86_SIM_L_STACK_VALUES_ERASE(17*8,8);X86_SIM_L_STACK_VALUES_ERASE(18*8,8);
  assert(X86_SIM_L_SV_BITS(17)==0 && X86_SIM_L_SV_PTR(17)==0 && X86_SIM_L_SV_TAG_GET(17)==0);
 }
 for(unsigned b=0;b<sizeof(bits)/sizeof(bits[0]);b++) for(unsigned t=0;t<=9;t++) {
  X86_SIM_L_STACK_VALUES_SAVE(17*8,8,(void *)(long)bits[b],t);
  X86_SIM_L_STACK_VALUES_SAVE(18*8,8,(void *)(long)bits[b],t);
  struct x86_sim_stack_value x=X86_SIM_L_STACK_VALUES_READ(17*8,8),y=X86_SIM_L_STACK_VALUES_READ(18*8,8);
  assert(x.tag==y.tag && x.pointer==y.pointer);cases++;
 }
 for(unsigned b=0;b<sizeof(bits)/sizeof(bits[0]);b++) for(unsigned width=1;width<=4;width*=2) for(unsigned off=0;off+width<=8;off++) {
  X86_SIM_L_STACK_VALUES_SAVE(17*8,8,(void *)(long)bits[b],0);
  X86_SIM_L_STACK_VALUES_SAVE(18*8,8,(void *)(long)bits[b],0);
  { X86_SIM_L_STACK_SCALAR_PATCH_DECL(17*8+off,width,~bits[b],1);
    X86_SIM_L_STACK_VALUES_ERASE(17*8+off,width);X86_SIM_L_STACK_SCALAR_PATCH_SAVE(); }
  { X86_SIM_L_STACK_SCALAR_PATCH_DECL(18*8+off,width,~bits[b],1);
    X86_SIM_L_STACK_VALUES_ERASE(18*8+off,width);X86_SIM_L_STACK_SCALAR_PATCH_SAVE(); }
  struct x86_sim_stack_value x=X86_SIM_L_STACK_VALUES_READ(17*8,8),y=X86_SIM_L_STACK_VALUES_READ(18*8,8);
  __u64 mask=(~0ULL >> (64-width*8)) << (off*8);
  assert(x.tag==9 && x.tag==y.tag && x.pointer==y.pointer);
  assert((__u64)(long)x.pointer==((bits[b]&~mask)|((~bits[b]<<(off*8))&mask)));cases++;
 }
 sp=-128;
 X86_SIM_L_STACK_VALUES_SAVE(17*8,8,(void *)1234,0);
 struct x86_sim_stack_value expired=X86_SIM_L_STACK_VALUES_READ(17*8,8);
 assert(expired.tag==0 && expired.pointer==0);cases++;
 printf("paired-cell equivalence: %u cases\n",cases);
}
