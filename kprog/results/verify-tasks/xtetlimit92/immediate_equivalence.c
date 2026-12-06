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
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() (sp)
#define X86_SIM_L_STACK_ADD_NATIVE_BASE(V) ((V)+=0x10000000U)
#define X86_SIM_STACK_SPLIT_WORD(I) ((I)==17)
#define X86_SIM_L_MEMORY_TAG(T) (((T)>=1 && (T)<=4) || (T)==6)
#ifdef TEST_NAMED
#define X86_SIM_STACK_VALUE_WORDS(OP) OP(0) OP(1) OP(2) OP(3) OP(4) OP(5) OP(6) OP(7) OP(8) OP(9) OP(10) OP(11) OP(12) OP(13) OP(14) OP(15) OP(16) OP(17) OP(18) OP(19) OP(20) OP(21) OP(22) OP(23) OP(24) OP(25) OP(26) OP(27) OP(28) OP(29) OP(30) OP(31) OP(32) OP(33) OP(34)
#endif
#include "verifier_range_shaping.h"
#include <string.h>
struct snapshot { __u8 tags[35]; __u64 bits[35]; void *ptr[35]; unsigned char bytes[280]; };
static struct snapshot apply(unsigned index, unsigned width, __s64 sp, unsigned tag, __u64 value, int fused) {
 X86_SIM_L_DECLARE_STACK_VALUES();
 struct snapshot result={0};
#define INIT(I) do { unsigned t=(tag+(I))%16; X86_SIM_L_SV_PUT(I,(void *)(long)(value^(I)),t); X86_SIM_L_SV_TAG_SET(I,t); } while(0);
 X86_SIM_L_SV_EACH(INIT)
#undef INIT
 memset(result.bytes,0xa5,sizeof(result.bytes));
 if (!fused || !X86_SIM_L_STACK_REPLACES_CELL(index,width))
  X86_SIM_L_STACK_VALUES_ERASE(index,width);
 /* Native byte writes are independent of the metadata update. */
 for(unsigned j=0;j<width;j++) result.bytes[index+j]=(value>>(8*j))&255;
 X86_SIM_L_STACK_VALUES_SAVE_IMM(index,width,value);
 if(width==8) X86_SIM_L_STACK_VALUES_SAVE(index,width,(void *)(long)value,X86_SIM_TAG_SCALAR);
#define SNAP(I) do { result.tags[I]=X86_SIM_L_SV_TAG_GET(I); result.ptr[I]=X86_SIM_L_SV_PTR(I); result.bits[I]=X86_SIM_L_SV_BITS(I); } while(0);
 X86_SIM_L_SV_EACH(SNAP)
#undef SNAP
 return result;
}
int main(void) {
 const __u64 values[]={0,1,0xff,0x100,0x80000000ULL,0x100000000ULL,0x8000000000000000ULL,~0ULL,0x123456789abcdef0ULL};
 const __s64 frames[]={-280,-216,-208,-144,-128,0};
 unsigned cases=0,fused=0;
 for(unsigned t=0;t<16;t++) for(unsigned v=0;v<9;v++) for(unsigned f=0;f<6;f++)
  for(unsigned width=1;width<=8;width*=2) for(unsigned index=0;index+width<=280;index++) {
   __s64 sp=frames[f];
   struct snapshot a=apply(index,width,sp,t,values[v],0),b=apply(index,width,sp,t,values[v],1);
   assert(memcmp(&a,&b,sizeof(a))==0);cases++;
   fused+=!!X86_SIM_L_STACK_REPLACES_CELL(index,width);
  }
 __s64 sp=-280;
 assert(X86_SIM_L_STACK_REPLACES_CELL(64,8));
 assert(X86_SIM_L_STACK_REPLACES_CELL(72,8));
 assert(!X86_SIM_L_STACK_REPLACES_CELL(65,8));
 assert(!X86_SIM_L_STACK_REPLACES_CELL(64,4));
 assert(!X86_SIM_L_STACK_REPLACES_CELL(64,2));
 assert(!X86_SIM_L_STACK_REPLACES_CELL(64,1));
 assert(!X86_SIM_L_STACK_REPLACES_CELL(280,8));
 assert(!X86_SIM_L_STACK_REPLACES_CELL((__u64)-8,8));
 sp=-208; assert(!X86_SIM_L_STACK_REPLACES_CELL(64,8));
 printf("immediate publication equivalence: %u cases, %u fused, seven changed-premise rejections\n",cases,fused);
}
