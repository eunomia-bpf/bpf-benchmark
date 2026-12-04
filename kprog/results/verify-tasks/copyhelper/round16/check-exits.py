from pathlib import Path
import importlib.util,sys,subprocess,types
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper16');R=Path('/workspaces/kprog-raw/copyhelper6/round16')
sys.path[:0]=[str(W/'kprog'),str(W/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as isa
import verifier_shaping as candidate
old=types.ModuleType('baseline_shaping');old.__file__=str(W/'kprog/verifier_shaping.py');sys.modules[old.__name__]=old
exec(compile(subprocess.check_output(['git','-C',str(W),'show','dbab1b1174:kprog/verifier_shaping.py'],text=True),old.__file__,'exec'),old.__dict__)
P=Path('/workspaces/kprog-raw/copyhelper14/gen-x86/x86_kvm_corpus_20261201_143829_608812-post-LfbSoQ')
ins,*_=isa.parse_proof_object_program('trusted_x86',P);copies=candidate.x86_scalar_copy_loops(ins,isa=isa)
pre=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
static __u64 regs[64]; static uintptr_t origin; static int fault_at;
static __u8 load(const __u8 *p) { return fault_at >= 0 && (uintptr_t)p == origin + fault_at ? 0 : *p; }
#define __bpf__ 1
#define X86_SIM_TAG_MAP_VALUE 3
#define X86_WIDTH_8 8
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_L_REG_TAG(R) 3
#define X86_SIM_L_READ_REG_PTR(R) ((void *)(uintptr_t)regs[R])
#define X86_SIM_L_COPY_SCALAR8_INTO(H,R,B,S,D) do { (H)=0; (R)=0; } while(0)
#define X86_SIM_L_WRITE_REG_WIDTH(R,V,W) (regs[R]=(V))
#define KPROG_X86_MEM_LOAD(P,W) load(P)
#define KPROG_X86_MEM_STORE(P,W,V) (*(P)=(V))
#define bpf_for(I,A,B) for ((I)=(A);(I)<(B);++(I))
'''
regs=sorted(set(v[0] for v in isa.REGS.values()));pre+='\n'.join(f'#define {r} {i}' for i,r in enumerate(regs))+'\n'
functions=[]
for j,pc in enumerate([0xe2d,0x2a85]):
 copy=copies[pc];window,bound,counter,temp,byte,src,dst,save,after=copy
 for label,mod in [('old',old),('new',candidate)]:
  lines=[];mod.append_x86_scalar_copy(lines,copy,isa=isa,dead_flags=(True,True))
  functions.append(f'static int {label}{j}(__u8 *dst,__u8 *src) {{ regs[{src}]=(uintptr_t)src; regs[{dst}]=(uintptr_t)dst;\n'+'\n'.join(lines)+f'\nreturn -1;\nx86_l_{after:x}: return 0;\nx86_l_{isa.branch_target(window[1].operands[0]):x}: return 1;\n}}\n')
main=r'''
int main(void) {
 unsigned cases=0; int positions[]={-1,0,1,7,63,4094,4095}; int offsets[]={-1,0,1,8192};
 int (*old[])(__u8*,__u8*)={old0,old1}; int (*new[])(__u8*,__u8*)={new0,new1};
 for(int form=0;form<2;form++) for(int o=0;o<4;o++) for(int z=0;z<7;z++) for(int f=0;f<7;f++) {
  __u8 a[18000],b[18000]; __u64 saved[64]; memset(a,65,sizeof(a));
  if(positions[z]>=0)a[4096+positions[z]]=0;memcpy(b,a,sizeof(a));
  memset(regs,0,sizeof(regs)); fault_at=positions[f];origin=(uintptr_t)(a+4096);
  int x=old[form](a+4096+offsets[o],a+4096);memcpy(saved,regs,sizeof(regs));
  memset(regs,0,sizeof(regs));origin=(uintptr_t)(b+4096);
  int y=new[form](b+4096+offsets[o],b+4096);
  /* Source and destination registers contain corresponding buffer addresses. */
  for(int k=0;k<64;k++) { if(saved[k]>=(uintptr_t)a && saved[k]<(uintptr_t)(a+18000))saved[k]=(uintptr_t)b+(saved[k]-(uintptr_t)a); }
  if(x!=y || memcmp(a,b,sizeof(a)) || memcmp(saved,regs,sizeof(regs))) {printf("case failed %d %d %d %d\n",form,o,z,f);return 1;} cases++;
 }
 printf("%u emitted-copy cases passed: byte order, overlap, fault zero, suffix, count, last byte, exits, register state\n",cases);return 0;
}
'''
(R/'exit-semantics.c').write_text(pre+'\n'.join(functions)+main)
exe='/var/tmp/kprog-tmp/copyhelper16-exits'
subprocess.run(['clang-18','-O2',str(R/'exit-semantics.c'),'-o',exe],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run([exe],check=True,stdin=subprocess.DEVNULL,capture_output=True,text=True);(R/'exit-semantics.log').write_text(p.stdout);print(p.stdout,end='')
