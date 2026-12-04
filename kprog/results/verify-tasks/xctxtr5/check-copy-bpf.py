import pathlib,sys,subprocess
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xctxtr5/kprog/x86/micro-prog')
import generate_micro_sim_proofs as g
p=pathlib.Path('/workspaces/kprog-raw/xctxtr3/round2/gen/x86_kvm_corpus_20261201_143829_608812-post-4ZLWnI')
i,f,e,r=g.parse_native_linked_program('trusted_x86',p)
c=g.x86_scalar_copy_loops(i,isa=g)[0x2d7a]; out=[]
g.append_x86_scalar_copy(out,c,isa=g,dead_flags=(True,True))
s='''#define __BPF__ 1
#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint64_t __u64; typedef uint32_t __u32;
enum { X86_RCX, X86_RAX, X86_RSI, X86_RDX, X86_RDI, X86_WIDTH_8, X86_WIDTH_32, X86_WIDTH_64, X86_OP_MOV_LOAD, X86_OP_MOV_STORE_REG };
uint64_t regs[5]; int __x86_inline_bindings;
#define X86_SIM_L_READ_REG_PTR(R) ((void *)(uintptr_t)regs[R])
#define X86_SIM_L_REG_TAG(R) 6
#define X86_SIM_TAG_MAP_VALUE 6
#define bpf_for(I,S,E) for ((I)=(S);(I)<(E);(I)++)
#define KPROG_X86_MEM_LOAD(P,W) (*(const unsigned char *)(P))
#define KPROG_X86_MEM_STORE(P,W,V) (*(unsigned char *)(P)=(V))
typedef unsigned char __u8;
#define X86_SIM_L_READ_REG(R) regs[R]
#define X86_SIM_L_WRITE_REG_WIDTH(R,V,W) (regs[R]=(V))
#define X86_SIM_L_COPY_SCALAR8_INTO(H,R,B,S,D) ((H)=0)
#define X86_MEM_AUX(R,S) R
#define X86_MEM_AUX_FULL(R,S,W) R
#define x86_simm(V) V
#define x86_sim_inline_fault_load(...) 0
#define X86_SIM_RUN_OP(OP,D,S,W,A,I) do { if ((OP)==X86_OP_MOV_LOAD) regs[D]=*((unsigned char *)(uintptr_t)regs[S]+regs[A]); else *((unsigned char *)(uintptr_t)regs[D]+regs[A])=(unsigned char)regs[S]; } while(0)
static int run(void) {
'''+ '\n'.join(out)+'''\nx86_l_2d97: return 1;
x86_l_2ded: return 2;
}
int main(void) {
 unsigned char src[4096], dst[4096], expected[4096]; unsigned cases=0;
 for (int zero=-1;zero<4096;zero++) {
  memset(src,0xa5,sizeof(src)); memset(dst,0x5a,sizeof(dst)); memset(expected,0x5a,sizeof(expected));
  if (zero>=0) src[zero]=0;
  uint64_t count=0, temp=0xfeed, byte=0x12345678;
  while(count!=4095) {temp=count+1;byte=src[count];expected[count]=byte;count=temp;if(!byte)break;}
  regs[X86_RCX]=0;regs[X86_RAX]=0xfeed;regs[X86_RSI]=0x12345678;
  regs[X86_RDX]=(uintptr_t)src;regs[X86_RDI]=(uintptr_t)dst;
  int exit=run();
  if(regs[X86_RCX]!=count||regs[X86_RAX]!=temp||regs[X86_RSI]!=byte||memcmp(dst,expected,sizeof(dst))||exit!=(byte==0?1:2)) return 1;
  cases++;
 }
 printf("copy differential cases=%u passed%c",cases,10);return 0;
}
'''
p=pathlib.Path('/var/tmp/kprog-tmp/xctxtr5/copy-check.c');p.write_text(s)
subprocess.run(['cc','-O2',str(p),'-o',str(p.with_suffix(''))],check=True)
subprocess.run([str(p.with_suffix(''))],check=True)
