import importlib.util,sys,tempfile,subprocess
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-copyhelper124');sys.path[:0]=[str(root/'kprog'),str(root/'kprog/x86/micro-prog')]
spec=importlib.util.spec_from_file_location('emission_isa',root/'kprog/x86/micro-prog/generate_micro_sim_proofs.py');isa=importlib.util.module_from_spec(spec);sys.modules[spec.name]=isa;spec.loader.exec_module(isa)
import verifier_shaping as shaping
lines=[];shaping.append_x86_residual_index(lines,('X86_RAX','DWORD PTR [rsp+0x20]',4095),isa=isa)
lines+=['X86_SIM_L_WRITE_REG_WIDTH(X86_RAX, old_index, X86_WIDTH_32);','#endif']
header=r"""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#define __bpf__ 1
#define X86_RAX 0
#define X86_RSP 1
#define X86_REG_NONE 0
#define X86_WIDTH_32 32
#define X86_MEM_AUX(a,b) 0
#define X86_SIM_L_READ_MEM_VALUE(b,a,o,w,x) ((uint32_t)length)
#define X86_SIM_L_WRITE_REG_WIDTH(r,v,w) (result=(uint32_t)(v), tag=0)
int main(void) {
unsigned cases=0;
for(uint64_t n=0;n<4096;++n) for(unsigned f=0;f<64;++f) {
 uint64_t length=n | (UINT64_C(0xa5a5a5a5)<<32),result=UINT64_MAX;
 unsigned tag=7, flags=f;
"""
footer=r"""
 assert(result==(n & ~UINT64_C(1)));
 assert(tag==0 && flags==f);
 ++cases;
}
printf("%u emitted-index, upper-register, tag and flag cases passed\n",cases);
}
"""
with tempfile.TemporaryDirectory(dir='/var/tmp/kprog-tmp/copyhelper124') as d:
 p=Path(d)/'unit.c';p.write_text(header+'\n'.join(lines)+footer)
 subprocess.run(['cc','-O2','-Wall','-Werror',str(p),'-o',str(Path(d)/'unit')],check=True,stdin=subprocess.DEVNULL)
 subprocess.run([str(Path(d)/'unit')],check=True,stdin=subprocess.DEVNULL)
