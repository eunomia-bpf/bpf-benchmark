#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
#define X86_WIDTH_32 4
#define X86_WIDTH_64 8
#define X86_RSP 4
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_STACK 4
#define KPROG_X86_CMOV_MEM_DISP(I) 0
#define X86_SIM_L_READ_RECOVERY_MEM(...) 0
#define KPROG_X86_CMOV_MEM_CONDITION(A) (A)
#define KPROG_X86_CMOV_CONDITION(A) (A)
#define KPROG_X86_CMOV_WIDTH(F) (F)
#define KPROG_X86_CMOV_MEM_WIDTH(A,F) (F)
#define X86_SIM_L_READ_MEM_VALUE(...) 0
#define X86_SIM_L_READ_REG(R) values[R]
#define X86_SIM_L_REG_VALUE(R) ((void*)(uintptr_t)values[R])
#define X86_SIM_L_REG_TAG(R) 0
#define X86_SIM_L_EVAL_CC(C) condition
#define KPROG_X86_CMOV_WRITEBACK(W) (W)
#define KPROG_X86_CMOV_WRITEBACK_POINTER_TAG 1
#define X86_SIM_L_WRITE_REG_WIDTH(R,V,W) do { values[R]=(W)==4?(__u32)(V):(__u64)(V); } while(0)
#define X86_SIM_L_WRITE_MOV_REG_PTR(R,S,V,T) do { values[R]=(__u64)(uintptr_t)(V); } while(0)
#include "cmov_handler.h"
static __u64 values[2]; static int condition;
int main(void) {
 const __u64 inputs[]={0,1,0x7fffffff,0x80000000,0xffffffffULL,0x100000000ULL,0xffffffffffffffffULL};
 unsigned count=0;
 for(unsigned d=0;d<7;d++) for(unsigned s=0;s<7;s++) for(condition=0;condition<2;condition++) {
  values[0]=inputs[d];values[1]=inputs[s];
  X86_SIM_L_EXEC_CMOV(0,1,X86_WIDTH_32,0);
  __u64 ordinary=values[0];
  values[0]=inputs[d];values[1]=inputs[s];
  __u32 value=X86_SIM_L_EVAL_CC(0)?(__u32)(__u64)(uintptr_t)X86_SIM_L_REG_VALUE(1):(__u32)(__u64)(uintptr_t)X86_SIM_L_REG_VALUE(0);
  X86_SIM_L_WRITE_REG_WIDTH(0,value,X86_WIDTH_32);
  assert(ordinary==values[0]);assert(values[1]==inputs[s]);count++;
 }
 printf("ordinary and scalar CMOV32 agree: %u cases\n",count);
}
