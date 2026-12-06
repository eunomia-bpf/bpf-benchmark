#include "kprog/arm64/arm64_sim_local_bpf.h"
#include <stdio.h>
#include <string.h>
unsigned long native_lab_entry_input(unsigned int kind) { return 0; }
struct result { union arm64_sim_gpr cells[KPROG_ARM64_GPR_COUNT]; __u8 tags[KPROG_ARM64_GPR_COUNT]; __s64 sp; unsigned releases; };
#undef ARM64_SIM_L_STACK_RELEASE
#define ARM64_SIM_L_STACK_RELEASE(OLD) do { if (__a64_sp > (OLD)) ++out.releases; } while (0)
static struct result write_reg(int compact,unsigned reg,unsigned width,__u64 value,int tag) {
 struct result out; memset(&out,0,sizeof(out));
 union arm64_sim_gpr *__a64_cells[KPROG_ARM64_GPR_COUNT];
 __u8 *__a64_tag_cells[KPROG_ARM64_GPR_COUNT];
 __s64 __a64_sp=-16; __u64 __a64_numeric_sp=0,__a64_numeric_return=0;
 __u8 __a64_numeric_sp_valid=0,__a64_numeric_return_valid=0;
 for(unsigned i=0;i<KPROG_ARM64_GPR_COUNT;i++){out.cells[i].x=0x1234+i;out.tags[i]=3;__a64_cells[i]=&out.cells[i];__a64_tag_cells[i]=&out.tags[i];}
 if(tag<0){
  if(compact){ARM64_SIM_L_WRITE_GPR_WIDTH(reg,value,width);}
  else {ARM64_SIM_L_WRITE_REG_WIDTH_IMPL(reg,value,width);}
 } else {
  if(compact){ARM64_SIM_L_WRITE_GPR_PTR_TAG(reg,(void*)(long)value,tag);}
  else {ARM64_SIM_L_WRITE_REG_PTR_TAG_IMPL(reg,(void*)(long)value,tag);}
 }
 out.sp=__a64_sp;return out;
}
int main(void){
 unsigned widths[]={1,2,4,8};__u64 values[]={0,1,0xffffffffULL,0x100000000ULL,~0ULL};unsigned n=0;
 for(unsigned reg=0;reg<32;reg++)for(unsigned w=0;w<4;w++)for(unsigned v=0;v<5;v++)for(int tag=-1;tag<11;tag++){
  unsigned r=reg==31?ARM64_REG_NONE:reg;if(r==ARM64_SP)return 3;
  struct result a=write_reg(0,r,widths[w],values[v],tag),b=write_reg(1,r,widths[w],values[v],tag);
  if(memcmp(&a,&b,sizeof(a))){printf("difference %u %u %u %d\n",r,w,v,tag);return 1;}n++;
 }
 printf("%u actual-header writer equivalence cases pass\n",n);return 0;
}
