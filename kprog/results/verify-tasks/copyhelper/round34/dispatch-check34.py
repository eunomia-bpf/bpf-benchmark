from pathlib import Path
import subprocess
r=Path('/workspaces/kprog-raw/copyhelper34');s=Path('/var/tmp/kprog-tmp/copyhelper34/semantic');s.mkdir(parents=True,exist_ok=True)
c="""#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_SIM_TAG_ABI 3
#define KPROG_ABI_KIND_SKB 2
static unsigned tag, __a64_sim_is_xdp, __a64_sim_abi_kind, trace;
static __s64 off;
#define ARM64_SIM_L_MEM_BASE_OFF_INTO(O,A,I,M) ((O)=off+(M)+(I)+(A))
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define KPROG_ARM64_MEM_READ_SRC_INTO(O,S,T,W) ((O)=((S)?19:((T)*7+(W))))
#define ARM64_SIM_L_XDP_READ_INTO(O,B,F,W) (trace=1,(O)=((B)*17+(F)*3+(W)))
#define ARM64_SIM_L_SKB_READ_INTO(O,B,F,W) (trace=2,(O)=((B)*23+(F)*5+(W)))
#define ARM64_SIM_L_MEM_READ_ADDRESS_INTO(O,B,F,W,T,S) (trace=3,(O)=((B)*29+(F)*11+(W)+(T)*13+(S)*31))
"""
for n in ['before','after']:
 c+=(r/('dispatch-'+n+'.h')).read_text().replace('#define ARM64_SIM_L_MEM_READ_INTO(', '#define '+n.upper()+'(')
c+="""int main(void) { unsigned count=0;
for(tag=0;tag<256;tag++) for(__a64_sim_is_xdp=0;__a64_sim_is_xdp<2;__a64_sim_is_xdp++)
for(__a64_sim_abi_kind=0;__a64_sim_abi_kind<4;__a64_sim_abi_kind++) for(unsigned base=0;base<33;base++)
for(unsigned width=0;width<4;width++) for(off=-2;off<=2;off++) {
__u64 a=0,b=0;trace=0;BEFORE(a,base,1,2,3,4,width);unsigned t=trace;
trace=0;AFTER(b,base,1,2,3,4,width);if(a!=b||trace!=t)return 1;count++;
} printf("%u access-dispatch value and read-route comparisons passed",count); putchar(10); }
"""
(s/'check.c').write_text(c)
subprocess.run(['cc','-O2','-Wall','-Werror',str(s/'check.c'),'-o',str(s/'check')],check=True)
subprocess.run([str(s/'check')],check=True)
