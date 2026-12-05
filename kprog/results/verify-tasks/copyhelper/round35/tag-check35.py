from pathlib import Path
import subprocess
r=Path('/workspaces/kprog-raw/copyhelper35');w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper35');s=Path('/var/tmp/kprog-tmp/copyhelper35/semantic');s.mkdir(parents=True,exist_ok=True)
c='''#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_WIDTH_64 3
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_ABI 3
#define ARM64_SIM_TAG_RELOC_ADDR 6
#define ARM64_SIM_TAG_MAP_PTR 7
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_PACKET 4
#define ARM64_SIM_TAG_PACKET_END 5
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE known
#define ARM64_SIM_ABI_KIND_RAW 0
#define KPROG_ABI_KIND_SKB 2
#define KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER 1
#define KPROG_ARM64_MEM_BASE_SRC(S) (S)
static unsigned tag,known,trace,__a64_sim_abi_kind,__a64_sim_is_xdp;
static __s64 off,__a64_sp=1024;
static char memory[8192];
static void *__a64_sim_helper_ctx=memory,*__a64_sim_helper_abi_base=memory+128;
#define ARM64_SIM_L_MEM_BASE_OFF_INTO(O,A,I,M) ((O)=off+(M)+(I)+(A))
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) ((O)=memory+(B)*128)
#define ARM64_SIM_L_STACK_READ_TAG_INTO(O,A,W) (trace|=1,(O)=((A)+(W)))
#define KPROG_ABI_LOAD_TAG_INTO(O,K,F,S,P,E) (trace|=2,(O)=((K)+(F)+(S)+(P)+(E)))
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() (trace|=4)
'''
c+=(w/'kprog/formal/generated/arm64_mem_dispatch.h').read_text()
for n in ['before','after']:c+=(r/('tag-'+n+'.h')).read_text().replace('#define ARM64_SIM_L_MEM_READ_TAG_INTO(', '#define '+n.upper()+'(')
c+='''int main(void){unsigned count=0;
for(tag=0;tag<256;tag++) for(unsigned base=0;base<32;base++) for(unsigned k=0;k<2;k++)
for(unsigned width=0;width<4;width++) for(__a64_sim_abi_kind=0;__a64_sim_abi_kind<4;__a64_sim_abi_kind++)
for(__a64_sim_is_xdp=0;__a64_sim_is_xdp<2;__a64_sim_is_xdp++) for(off=-1;off<=1;off++) {
known=k?base:99;__u8 a=0,b=0;trace=0;BEFORE(a,base,0,0,0,0,width);unsigned t=trace;
trace=0;AFTER(b,base,0,0,0,0,width);if(a!=b||trace!=t)return 1;count++;
}printf("%u tag, routing and refusal comparisons passed",count);putchar(10);}
'''
(s/'check.c').write_text(c);subprocess.run(['cc','-O2','-Wall','-Werror',str(s/'check.c'),'-o',str(s/'check')],check=True);subprocess.run([str(s/'check')],check=True)
