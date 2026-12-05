from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/xtetlimit13');T=Path('/var/tmp/kprog-tmp/xtetlimit13-check');T.mkdir(parents=True,exist_ok=True)
def macro(s,name):
 a=s.splitlines();i=next(i for i,l in enumerate(a) if l.startswith('#define '+name+'('));j=i
 while a[j].endswith('\\'):j+=1
 return '\n'.join(a[i:j+1])+'\n'
common=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t __u8;typedef uint32_t __u32;typedef uint64_t __u64;typedef int64_t __s64;
static unsigned char mem[160];static unsigned tags[20],seq,sp;static unsigned off,n,value,tag;
#define X86_SIM_TAG_STACK 1
#define X86_SIM_TAG_SCALAR 0
#define X86_RDI 1
#define X86_RSI 2
#define X86_RDX 3
#define X86_RAX 4
#define X86_WIDTH_8 1
#define X86_WIDTH_16 2
#define X86_WIDTH_32 4
#define X86_WIDTH_64 8
#define X86_SIM_L_READ_REG_PTR(R) (mem+off)
#define X86_SIM_L_READ_REG(R) ((R)==X86_RDX?n:value)
#define X86_SIM_L_REG_TAG(R) tag
#define KPROG_X86_CALLMEM_COUNT_SOURCE(R) 1
#define KPROG_X86_CALLMEM_COUNT_REG 1
#define KPROG_X86_CALLMEM_KIND(R) (R)
#define KPROG_X86_CALLMEM_COPY 1
#define X86_SIM_L_ARCHITECTURAL_FAULT() __builtin_trap()
#define X86_SIM_L_STACK_ALIAS_OFFSET(A) ((unsigned char *)(A)-mem)
#define X86_SIM_L_STACK_INDEX(O) (O)
#define X86_SIM_L_STACK_SP() sp
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_UNSPECIFIED() (++seq)
#define X86_SIM_L_STACK_VALUES_CLEAR() memset(tags,0,sizeof(tags))
#define X86_SIM_L_STACK_VALUES_ERASE_BYTES(O,W) do {for(unsigned z=0;z<(W);z++)tags[((O)+z)/8]=0;}while(0)
#define KPROG_X86_MEM_STORE(A,W,V) do {__u64 v=(V);memcpy((A),&v,(W));}while(0)
#define KPROG_PTR_ADD64_BITS(A,I) ((unsigned char *)(A)+(I))
#define X86_SIM_L_LOAD_ADDR_TAGGED_INTO(V,A,W,T) ((V)=*(unsigned char *)(A))
#define X86_SIM_L_STORE_ADDR_TAGGED(A,W,V,T) __builtin_trap()
#define X86_SIM_L_WRITE_REG_PTR_TAG(R,P,T) ((void)0)
#define X86_SIM_L_STACK_VALUES_CALL_FRAME() ((void)0)
#define X86_SIM_L_HELPER_REGISTER_CLOBBERS() ((void)0)
'''
header=Path('kprog/x86/x86_sim_local_bpf.h').read_text()
loop=Path('kprog/formal/c/VerifierLoopShaping.h').read_text()
old=subprocess.check_output(['git','show','690ca06926:kprog/formal/c/VerifierLoopShaping.h'],text=True)
main=r'''
int main(void){unsigned long hash=0,cases=0;
for(off=0;off<97;off++)for(n=0;n<=32;n++)for(sp=0;sp<=160;sp+=40)for(value=0;value<=254;value+=127)for(tag=0;tag<=2;tag++){
memset(mem,0xa5,sizeof(mem));for(unsigned z=0;z<20;z++)tags[z]=z+1;seq=0;
X86_SIM_L_EXEC_CALL_MEM_STEP(0,0,1);
for(unsigned z=0;z<160;z++)hash=hash*33+mem[z];for(unsigned z=0;z<20;z++)hash=hash*33+tags[z];hash=hash*33+seq;cases++;
}printf("%lu %lu\n",cases,hash);}
'''
out={}
for mode,s in [('old',old),('new',loop)]:
 c=common+macro(header,'X86_SIM_L_STORE_ADDR_VALUE_OFFSET')
 c+='#define X86_SIM_L_CALLMEM_FOR(I,N) for((I)=0;(I)<(N);++(I))\n'
 if mode=='new':c+=macro(s,'X86_SIM_L_CALLMEM_FILL_CHUNK')
 c+=macro(s,'X86_SIM_L_EXEC_CALL_MEM_STEP')+main
 f=T/(mode+'.c');f.write_text(c)
 p=subprocess.run(['clang-18','-O2','-Werror',str(f),'-o',str(T/mode)],capture_output=True,text=True)
 if p.returncode:(R/'check-error.txt').write_text(p.stderr);raise SystemExit(p.stderr[:1600])
 out[mode]=subprocess.check_output([str(T/mode)],text=True).strip()
rec=dict(status='pass' if out['old']==out['new'] else 'fail',cases=144045,outputs=out,method='Actual fill macros: lengths 0..32, offsets 0..96, five stack pointers, three bytes, three tags; compare every byte, tag and released-stack observation')
(R/'fill-check.json').write_text(json.dumps(rec,indent=2));print(json.dumps(rec));assert rec['status']=='pass'
