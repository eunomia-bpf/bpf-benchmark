from pathlib import Path
import subprocess
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper32');r=Path('/workspaces/kprog-raw/copyhelper32')
p='kprog/arm64/arm64_sim_local_bpf.h';old=subprocess.check_output(['git','-C',str(w),'show','HEAD^:'+p],text=True);new=(w/p).read_text()
def macro(s,n,out):
 ls=s[s.index('#define '+n+'('):].splitlines();a=[]
 for l in ls:
  a.append(l)
  if not l.endswith(chr(92)):break
 return '\n'.join(a).replace('#define '+n+'(', '#define '+out+'(',1)+'\n'
c=r'''
#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_WIDTH_64 8
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_RETURN 2
#define ARM64_SIM_TAG_ABI 3
#define ARM64_SIM_TAG_RELOC_ADDR 4
#define ARM64_SIM_TAG_MAP_VALUE 5
#define ARM64_SIM_TAG_MAP_PTR 6
#define ARM64_SIM_TAG_PACKET 7
#define ARM64_SIM_TAG_PACKET_END 8
#define KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER 1
#define ARM64_SIM_ABI_KIND_RAW 0
#define KPROG_ABI_KIND_SKB 2
static unsigned known,tag,trace,env,__a64_sim_abi_kind,__a64_sim_is_xdp;
static __s64 __a64_sp=-64,off; static __u64 raw;
static char __a64_sim_helper_ctx[1],__a64_sim_helper_abi_base[1];
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE known
#define mark(N) (trace=trace*131+(N))
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) (mark(1),(O)=(void *)(uintptr_t)raw)
#define ARM64_SIM_L_READ_REG_RAW_INTO(O,B) (mark(2),(O)=raw)
#define ARM64_SIM_L_MEM_BASE_OFF_INTO(O,A,I,M) ((O)=off)
#define KPROG_ARM64_MEM_PREPOST_PRE_DELTA(A,M) 0
#define ARM64_SIM_L_UNSPECIFIED() (mark(3),env)
#define KPROG_ARM64_MEM_BASE_SRC(S) (S)
#define ARM64_SIM_L_STACK_READ_TAG_INTO(O,A,W) (mark(4),(O)=ARM64_SIM_TAG_STACK)
#define KPROG_ABI_LOAD_TAG_INTO(O,K,A,S,P,E) (mark(5),(O)=S)
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() mark(6)
#define ARM64_SIM_L_STACK_INDEX(A) (A)
#define ARM64_SIM_L_ADDRESS_OPACITY(A) ((void)0)
#define ARM64_SIM_L_STACK_INDEX_OPACITY(A,W) ((void)0)
#define KPROG_ARM64_STACK_WORD_INDEX(A) (A)
#define ARM64_SIM_L_STACK_PAYLOAD_LOAD(A) (mark(7),(__u64)(A))
'''
c+='#include "'+str(w/'kprog/formal/generated/arm64_mem_dispatch.h')+'"\n'
for n,short in [('ARM64_SIM_L_READ_FAULT_INTO','FAULT'),('ARM64_SIM_L_MEM_READ_TAG_INTO','TAG'),('ARM64_SIM_L_MEM_PAYLOAD_INTO','PAYLOAD')]:
 c+=macro(old,n,'OLD_'+short)+macro(new,n,'NEW_'+short)
c+=r'''
int main(void) { unsigned count=0; unsigned bases[]={5,6,31};unsigned widths[]={1,2,4,8}; __u64 values[]={0,1,4095,4096,0x8000000000000000ULL,UINT64_MAX};
for(unsigned k=0;k<2;k++)for(unsigned b=0;b<3;b++)for(tag=0;tag<10;tag++)for(unsigned wi=0;wi<4;wi++)for(unsigned abi=0;abi<3;abi++)for(env=0;env<2;env++)for(unsigned vi=0;vi<6;vi++) {
 known=k?5:99;unsigned base=bases[b]; if(base==known && (tag==ARM64_SIM_TAG_STACK||tag==ARM64_SIM_TAG_RETURN))continue;
 __a64_sim_abi_kind=abi;__a64_sim_is_xdp=0;raw=values[vi];off=-3;__u64 x,y,t;__u8 tx,ty;
 trace=0;OLD_FAULT(x,base,0,0,0);t=trace;trace=0;NEW_FAULT(y,base,0,0,0);if(x!=y||trace!=t)return 1;count++;
 trace=0;OLD_TAG(tx,base,0,0,0,0,widths[wi]);t=trace;trace=0;NEW_TAG(ty,base,0,0,0,0,widths[wi]);if(tx!=ty||trace!=t)return 2;count++;
 trace=0;OLD_PAYLOAD(x,base,0,0,0,0,raw,tx);t=trace;trace=0;NEW_PAYLOAD(y,base,0,0,0,0,raw,ty);if(x!=y||trace!=t)return 3;count++;
} printf("%u metadata, payload and fault comparisons passed\n",count); }
'''
(r/'metadata32.c').write_text(c)
p=subprocess.run(['cc','-O2','-Wall','-Wextra',str(r/'metadata32.c'),'-o','/var/tmp/kprog-tmp/copyhelper32/metadata32'],capture_output=True,text=True)
if p.returncode:raise RuntimeError(p.stderr[-2500:])
p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper32/metadata32'],capture_output=True,text=True,check=True);(r/'metadata-semantics32.txt').write_text(p.stdout);print(p.stdout.strip())
