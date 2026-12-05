from pathlib import Path
import importlib.util,sys,subprocess
w=Path('/var/tmp/kprog-worktrees/kprog-cptracee23')
sys.path[:0]=[str(w/'kprog/x86/micro-prog'),str(w/'kprog')]
s=importlib.util.spec_from_file_location('decode',w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');m=importlib.util.module_from_spec(s);sys.modules['decode']=m;s.loader.exec_module(m)
from verifier_shaping import x86_countdown_branches
old=Path('/workspaces/kprog-raw/cptracee20/gen-active/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD')
insns,*_=m.parse_proof_object_program('trusted_x86',old)
br=x86_countdown_branches(insns,isa=m)
assert 'bpf_for' in br[0x3fd9]
assert 'bpf_for' not in x86_countdown_branches(insns,isa=m,incoming=(0x3fe6,)).get(0x3fd9,'')
head=r"""#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef uint32_t __u32;
enum {X86_R10,X86_R11,X86_R13,X86_RAX};
#define X86_WIDTH_64 64
#define X86_OP_CMP_REG 1
#define X86_CC_NE 1
#define X86_SIM_L_READ_REG(r) v[r]
#define X86_SIM_L_TRUNC32(x) ((__u32)(x))
#define X86_SIM_L_WRITE_REG_WIDTH(r,x,w) (v[r]=(x))
#define bpf_for(i,a,b) for(i=(a);i<(b);++i)
#define X86_SIM_RUN_OP(op,a,b,w,aux,imm) do {left=v[a];right=v[b];kind=1;}while(0)
#define X86_SIM_L_EVAL_CC(cc) (left!=right)
#define X86_SIM_X86_JCC(cc,pc,tgt,label) do {if(left!=right)goto label;}while(0)
static int lowered(__u64*v,unsigned char*s,unsigned char*d,int*fk,__u64*fl,__u64*fr) {
__u64 left=0,right=0;int kind=0;
x86_l_3fd9:
"""
body=br[0x3fd9]+'\n'+br[0x3fdc]+r"""
v[X86_R13]=v[X86_R11]+1;
v[X86_RAX]=s[v[X86_R11]];
d[v[X86_R11]]=v[X86_RAX];
v[X86_R11]=v[X86_R13];
left=v[X86_RAX];right=0;kind=2;
"""+br[0x3ff4]+r"""
x86_l_3ff6: *fk=kind;*fl=left;*fr=right;return 1;
x86_l_40a4: *fk=kind;*fl=left;*fr=right;return 2;
}
int main(void) {
unsigned ns[]={0,1,2,15,255,4094,4095};int shifts[]={-3,-1,0,1,3,5000};int cases=0;
for(int b=0;b<7;b++)for(int q=0;q<6;q++)for(int z=0;z<4;z++){
unsigned n=ns[b],zero=z==0?0:z==1?1:z==2?n/2:n+1;
unsigned char a[16384],r[16384];memset(a,65,sizeof a);if(z<3)a[64+zero]=0;memcpy(r,a,sizeof a);
__u64 v[4]={n,0,92,91};unsigned count=0,next=92,byte=91;int ek=1,ex=2;__u64 el=n,er=0;
while(count<n){next=count+1;byte=r[64+count];r[64+shifts[q]+count]=byte;count=next;ek=2;el=byte;er=0;if(!byte){ex=1;break;}ek=1;el=n;er=count;}
int k;__u64 l,rr;int got=lowered(v,a+64,a+64+shifts[q],&k,&l,&rr);
if(memcmp(a,r,sizeof a)||v[1]!=count||v[2]!=next||v[3]!=byte||v[0]!=n||k!=ek||l!=el||rr!=er||got!=ex){printf("failed case %d\n",cases);return 1;}cases++;
}printf("%d differential cases passed\n",cases);
}
"""
p=Path('/var/tmp/kprog-tmp/cptracee23/check');p.mkdir(parents=True,exist_ok=True);(p/'check.c').write_text(head+body)
for define in ['-D__bpf__','-DNATIVE']:
 subprocess.run(['gcc','-O2',define,str(p/'check.c'),'-o',str(p/'check')],check=True,capture_output=True)
 result=subprocess.run([str(p/'check')],capture_output=True,text=True);print(define,result.stdout.strip());assert result.returncode==0
