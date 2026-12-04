from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-arange13');R=Path('/workspaces/kprog-raw/arange13');T=Path('/var/tmp/kprog-tmp/arange13')
text=r'''
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_X8 8
#define ARM64_X9 9
#define ARM64_WIDTH_32 32
#define ARM64_COND_HI 8
#define ARM64_COND_CS 2
#define KPROG_ARM64_WIDTH_MASK(w) ((w)==32 ? 0xffffffffULL : ~0ULL)
#define KPROG_ARM64_WIDTH_SIGN_MASK(w) ((w)==32 ? 0x80000000ULL : 0x8000000000000000ULL)
#include "kprog/formal/generated/arm64_flags.h"
#define ARM64_SIM_LOCAL_BPF_H
#include "kprog/verifier_range_shaping.h"
#define ARM64_SIM_L_READ_REG(r) regs[r]
#define ARM64_SIM_L_SET_SUB_FLAGS(a,b,w) KPROG_ARM64_SET_SUB_FLAGS(n,z,c,v,a,b,w)
static unsigned long checks;
static void check(uint64_t value,int oldc){
 uint64_t regs[32]={0};int n,z,c,v,taken=0;
 regs[8]=value;regs[9]=(value>>8)&0xffffffU;
 regs[23]=0xffffffffU;regs[21]=13;
 regs[24]=oldc?regs[21]:regs[23];
 ARM64_SIM_A64_CMP_LSR32(ARM64_X9,124ULL,ARM64_X8,31999U,4294967295U,ARM64_COND_HI,arm64_l_2cc0);
 goto done;
 arm64_l_2cc0:taken=1;
 done:;
 uint32_t slice=(value>>8)&0xffffffU,diff=slice-124U;
 int64_t signed_diff=(int64_t)(int32_t)slice-124;
 assert(taken==(slice>124));
 assert(n==(int)(diff>>31));assert(z==(slice==124));assert(c==(slice>=124));assert(v==(signed_diff<INT32_MIN||signed_diff>INT32_MAX));
 assert(regs[8]==value && regs[9]==slice);
 assert(regs[24]==(oldc?13:0xffffffffU));
 checks++;
}
int main(void){
 for(uint64_t x=0;x<65536;x++)for(int c=0;c<2;c++)check(x,c);
 uint64_t x=3;
 for(unsigned i=0;i<100000;i++){x=x*6364136223846793005ULL+1;check(x,i&1);}
 printf("%lu slice/flags/branch/CSEL checks passed\n",checks);
}
'''
(T/'slice-semantics.c').write_text(text)
subprocess.run(['cc','-O2','-std=gnu11','-I',str(W),str(T/'slice-semantics.c'),'-o',str(T/'slice-semantics')],check=True,stdin=subprocess.DEVNULL)
result=subprocess.check_output([str(T/'slice-semantics')],text=True,stdin=subprocess.DEVNULL)
(R/'slice-semantics.log').write_text(result)
print(result)
