from pathlib import Path
import json,subprocess
R=Path('/workspaces/kprog-raw/arange7');W=Path('/var/tmp/kprog-worktrees/kprog-arange7');T=Path('/var/tmp/kprog-tmp/arange7-check');T.mkdir(exist_ok=True)
em=json.load(open(R/'emissions.json'))['post-7Jk1zZ']
text=r'''
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_X8 8
#define ARM64_X10 10
#define ARM64_X20 20
#define ARM64_WIDTH_32 32
#define ARM64_WIDTH_64 64
#define ARM64_ALU_ADD 0
#define ARM64_SIM_TAG_SCALAR 0
#define KPROG_ARM64_WIDTH_MASK(w) ((w)==32 ? 0xffffffffULL : ~0ULL)
#define KPROG_ARM64_WIDTH_SIGN_MASK(w) ((w)==32 ? 0x80000000ULL : 0x8000000000000000ULL)
#include "kprog/formal/generated/arm64_flags.h"
#include "kprog/formal/generated/ptr_add.h"
#define ARM64_SIM_L_READ_REG(r) regs[r]
#define ARM64_SIM_L_REG_TAG(r) tags[r]
#define ARM64_SIM_L_READ_REG_PTR(r) ((void *)(uintptr_t)regs[r])
#define ARM64_SIM_L_SET_SUB_FLAGS(a,b,w) KPROG_ARM64_SET_SUB_FLAGS(n,z,c,v,a,b,w)
#define KPROG_ARM64_ALU_USE_POINTER(w,op,shift,scalar) (!(scalar))
#define ARM64_SIM_L_WRITE_REG_PTR_TAG(r,b,t) do {regs[r]=(uintptr_t)(b);tags[r]=(t);} while(0)
#define ARM64_SIM_L_WRITE_REG_WIDTH(r,b,w) do {regs[r]=(b);tags[r]=0;} while(0)
static unsigned long checks;
static void check(uint32_t value,uint64_t base,unsigned tag){
 uint64_t regs[32]={0};uint8_t tags[32]={0};int n,z,c,v,taken=0;
 regs[8]=value;regs[20]=base;regs[10]=0x1234;tags[20]=tag;tags[10]=17;
 EMISSION
 goto done;
 arm64_l_f0:taken=1;
 done:
 uint32_t diff=value-4U;int64_t signed_diff=(int64_t)(int32_t)value-4;
 assert(taken==(value>4));
 assert(n==(int)(diff>>31));assert(z==(value==4));assert(c==(value>=4));assert(v==(signed_diff<INT32_MIN||signed_diff>INT32_MAX));
 assert(regs[8]==value && regs[20]==base && tags[20]==tag);
 assert(regs[10]==(taken?0x1234:base+((uint64_t)value<<2)));
 assert(tags[10]==(taken?17:tag));
 checks++;
}
int main(void){
 uint64_t bases[]={0,1,0x7fffffffffffffffULL,0xffff888000000000ULL,~0ULL};uint32_t vals[]={0,1,3,4,5,0x7fffffff,0x80000000,0xffffffff};
 uint32_t state=3;
 for(unsigned i=0;i<65544;i++){uint32_t x=i<8?vals[i]:(state=state*1664525U+1013904223U);for(unsigned j=0;j<5;j++)for(unsigned tag=0;tag<8;tag++)check(x,bases[j],tag);}
 printf("%lu value/flags/branch/address/tag checks passed\n",checks);
}
'''
text=text.replace('EMISSION','\n'.join(em))
(T/'check.c').write_text(text)
q=subprocess.run(['cc','-O2','-std=gnu11','-I',str(W),str(T/'check.c'),'-o',str(T/'check')],capture_output=True,text=True);assert q.returncode==0,q.stderr
q=subprocess.run([str(T/'check')],capture_output=True,text=True);assert q.returncode==0,q.stderr
(R/'semantics.log').write_text(q.stdout);print(q.stdout)
