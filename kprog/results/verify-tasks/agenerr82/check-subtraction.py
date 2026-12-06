import ast,json,subprocess
from pathlib import Path
from types import SimpleNamespace as N
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr82'); R=Path('/workspaces/kprog-raw/agenerr82'); S=Path('/var/tmp/kprog-tmp/agenerr82');S.mkdir(exist_ok=True)
tree=ast.parse((W/'kprog/verifier_shaping.py').read_text());fn=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='append_compare_range'); scope={};exec(compile(ast.Module(body=[fn],type_ignores=[]),'<selected method>','exec'),scope)
insns=[N(mnemonic='sub',operands=('w13','w13','w14'),addr=0x3ac4),N(mnemonic='cmp',operands=('w13','#2'))];lines=[]
obj=N(insns=insns,isa=N(encode=lambda *a:N(dst='0',src2='1')),rodata_idents={},reloc_idents={})
assert scope['append_compare_range'](obj,lines,0,None)
body='\n'.join(lines);(R/'emitted-subtraction.c.txt').write_text(body+'\n')
code=r'''
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
typedef uint32_t __u32;typedef uint64_t __u64;
#define ARM64_WIDTH_32 32
#define ARM64_SIM_L_READ_REG(x) regs[x]
#define ARM64_SIM_L_WRITE_REG_WIDTH(d,v,w) (regs[d]=(uint32_t)(v))
static uint64_t cases;
static void check(uint64_t a,uint64_t b,unsigned flags) {
 uint64_t regs[2]={a,b};unsigned nzcv=flags;
 BODY
 uint32_t old=(uint32_t)a-(uint32_t)b;
 volatile uint16_t low=(uint16_t)old,high=(uint16_t)(old>>16);
 uint64_t rejoined=(uint32_t)low|((uint32_t)high<<16);
 uint64_t ref=(a-b)&UINT64_C(0xffffffff);
 assert(regs[0]==ref && regs[0]==rejoined && regs[1]==b && nzcv==flags);
 ++cases;
}
int main(void) {
 uint64_t edge[]={0,1,2,63,64,4094,4095,4096,65534,65535,65536,65537,0x7fffffff,0x80000000,0xfffffffe,0xffffffff,0x100000000ULL,0xffffffffffffffffULL};
 for(unsigned a=0;a<sizeof(edge)/sizeof(*edge);++a)for(unsigned b=0;b<sizeof(edge)/sizeof(*edge);++b)for(unsigned f=0;f<16;++f)check(edge[a],edge[b],f);
 for(uint64_t a=0;a<=65536;++a)for(unsigned b=0;b<=64;++b)check(a,b,a&15);
 uint64_t x=0x8ad90c41f5ULL;
 for(unsigned i=0;i<1000000;++i){x=x*6364136223846793005ULL+1;uint64_t a=x;x=x*6364136223846793005ULL+1;check(a,x,i&15);}
 printf("{\"status\":\"passed\",\"cases\":%llu,\"checks\":[\"modulo-32 difference\",\"halfword equivalence\",\"zero extension\",\"unchanged source and NZCV\"]}\n",(unsigned long long)cases);
}
'''.replace('BODY',body)
(S/'subtraction.c').write_text(code)
subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',str(S/'subtraction.c'),'-o',str(S/'subtraction')],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run([str(S/'subtraction')],check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'subtraction-check.json').write_text(p.stdout);print(p.stdout.strip())
