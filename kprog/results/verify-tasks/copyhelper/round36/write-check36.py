from pathlib import Path
import subprocess
r=Path('/workspaces/kprog-raw/copyhelper36');t=Path('/var/tmp/kprog-tmp/copyhelper36');w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper36')
c=r"""#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;typedef int64_t __s64;typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_ABI 3
#define ARM64_SIM_TAG_SCALAR 0
#define KPROG_ABI_KIND_SKB 2
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE known
#define KPROG_ARM64_MEM_BASE_SRC(S) (S)
#define KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER 1
static unsigned known,tag,__a64_sim_abi_kind; static __s64 __a64_sp=16;
static unsigned char memory[256]; static unsigned route;static __s64 at;static __u64 value;static unsigned width,outtag;
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) ((O)=memory+(B))
#define ARM64_SIM_L_SKB_WRITE(B,O,W,V) do {route=1;at=(B)+(O);width=(W);value=(V);}while(0)
#define ARM64_SIM_L_STACK_WRITE_TAG(A,W,V,T) do {route=2;at=(A);width=(W);value=(V);outtag=(T);}while(0)
#define ARM64_SIM_L_STORE_ADDR(A,W,V) do {route=3;at=(unsigned char*)(A)-memory;width=(W);value=(V);}while(0)
#include "kprog/formal/generated/arm64_mem_write_arm.h"
#include "write-before.h"
static void before(int b,int off,int wid,__u64 v,int t){ARM64_SIM_L_MEM_WRITE_AT(b,off,wid,v,t);}
#undef ARM64_SIM_L_MEM_WRITE_AT
#include "write-after.h"
static void after(int b,int off,int wid,__u64 v,int t){ARM64_SIM_L_MEM_WRITE_AT(b,off,wid,v,t);}
struct result {unsigned r;__s64 a;__u64 v;unsigned w,t;};
static struct result snapshot(void){return (struct result){route,at,value,width,outtag};}
int main(void){unsigned long n=0;for(tag=0;tag<256;tag++)for(known=0;known<33;known+=16)for(__a64_sim_abi_kind=0;__a64_sim_abi_kind<4;__a64_sim_abi_kind++)for(int b=0;b<32;b++)for(int o=-2;o<3;o++)for(int z=0;z<4;z++){
route=outtag=0;before(b,o,z,0xfeedface12345678ULL,tag);struct result a=snapshot();route=outtag=0;after(b,o,z,0xfeedface12345678ULL,tag);struct result d=snapshot();if(a.r!=d.r||a.a!=d.a||a.v!=d.v||a.w!=d.w||a.t!=d.t)return 1;n++;}printf("%lu write-route and byte-value comparisons passed
",n);}
"""
(t/'write-check.c').write_text(c.replace('passed'+chr(10), 'passed'+chr(92)+'n'))
subprocess.run(['cc','-std=gnu11','-O2','-I'+str(w),'-I'+str(r),str(t/'write-check.c'),'-o',str(t/'write-check')],check=True)
subprocess.run([str(t/'write-check')],check=True)
