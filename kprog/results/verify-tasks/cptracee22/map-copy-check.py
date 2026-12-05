from pathlib import Path
import importlib.util,sys,subprocess,json
w=Path(sys.argv[1] if len(sys.argv)>1 else '/workspaces/repository')
sys.path[:0]=[str(w/'kprog/x86/micro-prog'),str(w/'kprog')]
p=w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py'
s=importlib.util.spec_from_file_location('decode',p);m=importlib.util.module_from_spec(s);sys.modules['decode']=m;s.loader.exec_module(m)
from verifier_shaping import x86_countdown_branches
old=Path('/workspaces/kprog-raw/cptracee20/gen-active/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD')
insns,subs,end,ro=m.parse_proof_object_program('trusted_x86',old)
code=x86_countdown_branches(insns,isa=m)[0x3fd6]
assert '__x86_copy_maps' in code
regs=['RAX','RCX','RDX','RBX','RSP','RBP','RSI','RDI','R8','R9','R10','R11','R12','R13','R14','R15']
head='''#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
#define __bpf__ 1
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_MAP_VALUE 6
#define X86_WIDTH_8 8
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_OP_ALU_REG 0
#define X86_OP_TEST_REG 1
#define X86_OP_CMP_REG 2
#define X86_ALU_XOR 0
#define X86_SIM_L_READ_REG(r) v[r]
#define X86_SIM_L_READ_REG_PTR(r) ((__u8 *)(uintptr_t)v[r])
#define X86_SIM_L_REG_TAG(r) tag[r]
#define X86_SIM_L_WRITE_REG_WIDTH(r,x,w) (v[r]=(x))
#define X86_SIM_L_TRUNC32(x) ((__u32)(x))
#define KPROG_X86_MEM_LOAD(p,w) (*(volatile __u8 *)(p))
#define KPROG_X86_MEM_STORE(p,w,x) (*(volatile __u8 *)(p)=(x))
#define bpf_for(i,a,b) for(i=(a);i<(b);++i)
#define X86_SIM_RUN_OP(op,a,b,w,aux,imm) do { if(op==0){v[a]=0;flags=1;}else if(op==1){flags=(v[a]==0);}else{flags=(v[a]==v[b]);} }while(0)
static __u64 x86_sim_bpf_copy_scalar8_iter(void*d,__u64 s,__u32 n){abort();}
static __u64 x86_sim_bpf_copy_scalar8(void*d,__u64 s,__u32 n){abort();}
'''
head+='enum {'+','.join('X86_'+x for x in regs)+'};\n'
head+='static int lowered(__u64 *v,int *tag,int *fl){int flags=*fl;\n'+code+'''\nx86_l_3ff6: *fl=flags;return 1;
x86_l_40a4: *fl=flags;return 2;
}
'''
# Both gotos end their branch; the native loop independently determines its exit.
tail=r'''
int main(void){
  unsigned bounds[]={0,1,2,15,255,4094}; int shifts[]={-3,-1,0,1,3,5000};
  int cases=0;
  for(unsigned b=0;b<6;b++)for(unsigned q=0;q<6;q++)for(unsigned z=0;z<4;z++){
    unsigned n=bounds[b];unsigned zero=z==0?0:z==1?1:z==2?n/2:n+1;
    unsigned char a[16384],r[16384];memset(a,65,sizeof a);if(z<3)a[64+zero]=0;memcpy(r,a,sizeof a);
    __u64 v[16]={0};int tag[16]={0};v[X86_RSI]=(uintptr_t)(a+64);v[X86_RDI]=(uintptr_t)(a+64+shifts[q]);
    v[X86_R10]=n;v[X86_RAX]=91;v[X86_R13]=92;tag[X86_RSI]=tag[X86_RDI]=6;int fl=0;
    unsigned count=0;unsigned byte=91,temp=92;int expected=2,ef=1;
    while(count<n){temp=count+1;byte=r[64+count];r[64+shifts[q]+count]=byte;count=temp;if(!byte){expected=1;ef=1;break;}}
    int got=lowered(v,tag,&fl);
    if(memcmp(a,r,sizeof a)||v[X86_R11]!=count||v[X86_RAX]!=byte||v[X86_R13]!=temp||v[X86_R10]!=n||got!=expected||fl!=ef){fprintf(stderr,"case %d bound=%u shift=%d zero=%u failed\n",cases,n,shifts[q],zero);return 1;}cases++;
  }
  printf("%d map-copy semantic cases passed (zero count, byte exit, full count, overlapping ranges)\n",cases);
}
'''
scratch=Path('/var/tmp/kprog-tmp/cptracee22/check');scratch.mkdir(parents=True,exist_ok=True)
(scratch/'check.c').write_text(head+tail)
subprocess.run(['gcc','-O2','-Wall',str(scratch/'check.c'),'-o',str(scratch/'check')],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
p=subprocess.run([str(scratch/'check')],capture_output=True,text=True)
print(p.stdout.strip() or p.stderr.strip());sys.exit(p.returncode)
