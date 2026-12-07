import sys,json,types
from pathlib import Path
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper220');r=Path('/workspaces/kprog-raw/copyhelper220')
sys.path[:0]=[str(w/'kprog'),str(w/'kprog/x86/micro-prog')]
import generate_micro_sim_proofs as g
import verifier_shaping as s
ins,*_=g.parse_native_linked_program('trusted_x86',Path('/workspaces/kprog-raw/copyhelper216/gen-v2/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp'))
copy=s.x86_strided_copy_loops(ins,{0x43b9:4095},isa=g)[0x43a9]
lines=[];s.append_x86_strided_copy(lines,copy,isa=g)
(r/'emitted-loop.txt').write_text('\n'.join(lines)+'\n')
def step(lines,i,indent='\t'):
 code={0x43ab:'r[X86_RSI]=ld((void*)(uintptr_t)(r[X86_RDX]+r[X86_RAX]));',0x43af:'st((void*)(uintptr_t)(r[X86_RDI]+r[X86_RAX]),r[X86_RSI]);',0x43b9:'flags=cmpflags((uint32_t)r[X86_RCX],(uint32_t)n);',0x43bd:'r[X86_RCX]=(uint32_t)r[X86_RAX];'}[i.addr]
 lines.append(indent+code)
fake=types.SimpleNamespace(**{k:getattr(g,k) for k in ['reg_info','parse_mem_terms','is_mem']},append_step=step)
lines=[];s.append_x86_strided_copy(lines,copy,isa=fake)
body='\n'.join(lines).replace('x86_l_43c1','done')
prefix=r"""#include <stdint.h>
#include <string.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;
#define __BPF__ 1
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_TAG_MAP_VALUE 1
enum {X86_RAX,X86_RCX,X86_RSI,X86_RDX,X86_RDI};
struct bpf_iter_num {int at,end;};
static int bpf_iter_num_new(struct bpf_iter_num *i,int a,int b){i->at=a-1;i->end=b;return 0;}
static int *bpf_iter_num_next(struct bpf_iter_num *i){return ++i->at<i->end?&i->at:0;}
static void bpf_iter_num_destroy(struct bpf_iter_num*i){(void)i;}
static __u64 ld(void*p){__u64 x;memcpy(&x,p,8);return x;}
static void st(void*p,__u64 x){memcpy(p,&x,8);}
static __u64 cmpflags(uint32_t a,uint32_t b){__u64 f;asm volatile("cmp %2,%1;pushfq;pop %0":"=r"(f):"r"(a),"r"(b):"cc");return f&0x8d5;}
#define KPROG_X86_SBB_RESULT(a,b,c) ((a)-(b)-(c))
#define X86_SIM_L_SET_SUB_FLAGS(a,b,v,w) (flags=cmpflags((a),(b)))
#define X86_SIM_L_READ_MEM_VALUE(...) n
#define X86_SIM_L_READ_REG(a) r[a]
#define X86_SIM_L_READ_REG_PTR(a) ((void*)(uintptr_t)r[a])
#define X86_SIM_L_WRITE_REG_WIDTH(a,b,w) (r[a]=((w)==32?(uint32_t)(b):(uint64_t)(b)))
#define X86_SIM_L_REG_TAG(a) ((a)==X86_RDX?mode:1)
#define KPROG_PTR_ADD64_BITS(a,b) ((void*)((char*)(a)+(b)))
#define KPROG_X86_MEM_LOAD(a,...) ld(a)
#define KPROG_X86_MEM_STORE(a,w,b) st(a,b)
static void lowered(char*src,char*dst,__u64 n,int mode,__u64*out){__u64 r[5]={0,0,0,(uintptr_t)src,(uintptr_t)dst},flags=0;int __x86_copy_position;
"""
ending=r"""
done:out[0]=r[X86_RAX];out[1]=r[X86_RCX];out[2]=r[X86_RSI];out[3]=flags;
}
static void native(char*src,char*dst,__u64 n,__u64*out){__u64 a,c,v,f;
asm volatile("xor %%ecx,%%ecx;1:mov %%ecx,%%eax;mov (%%rdx,%%rax),%%rsi;mov %%rsi,(%%rdi,%%rax);lea 8(%%rcx),%%eax;add $16,%%ecx;cmp %4,%%ecx;mov %%eax,%%ecx;jbe 1b;pushfq;pop %3":"=&a"(a),"=&c"(c),"=&S"(v),"=r"(f):"m"(*(uint32_t*)&n),"d"(src),"D"(dst):"cc","memory");out[0]=a;out[1]=c;out[2]=v;out[3]=f&0x8d5;}
int main(void){unsigned char a[8400],b[8400];__u64 x[4],y[4];int shifts[]={-16,-8,-1,0,1,8,16,4200};unsigned cases=0;
for(unsigned n=8;n<=4095;n++)for(unsigned k=0;k<8;k++)for(int mode=0;mode<2;mode++){
for(unsigned j=0;j<sizeof(a);j++)a[j]=b[j]=(j*73+n*31)&255;
char*as=(char*)a+32,*bs=(char*)b+32;native(as,as+shifts[k],n,x);lowered(bs,bs+shifts[k],n,mode,y);
if(memcmp(a,b,sizeof a)||memcmp(x,y,sizeof x)){printf("mismatch n=%u shift=%d mode=%d\n",n,shifts[k],mode);return 1;}cases++;}
printf("differential cases=%u; memory, final registers and defined arithmetic flags agree\n",cases);return 0;}
"""
(r/'semantic-check.c').write_text(prefix+body+ending)
(r/'loop-evidence.json').write_text(json.dumps(dict(loop='0x43a9',mask=4095,native_context=[dict(P=hex(i.addr),mnemonic=i.mnemonic,operands=i.operands) for i in ins if 0x439e<=i.addr<=0x43de],identity='((uint32_t)position & (mask >> 3)) << 3 is below 2**23; scalar u32 and u64 writes coincide for the same value; RSP retains existing path'),indent=2)+'\n')
print('emitted P0x43a9; differential harness prepared')
