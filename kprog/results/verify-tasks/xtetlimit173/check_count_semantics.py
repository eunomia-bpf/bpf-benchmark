import importlib.util, subprocess, sys
from pathlib import Path
root=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit173')
sys.path.insert(0,str(root/'kprog/x86/micro-prog'))
import generate_micro_sim_proofs as g
raw=Path('/workspaces/kprog-raw/xtetlimit173');scratch=Path('/var/tmp/kprog-tmp/xtetlimit173')
sub=g.NativeInsn(0,'sub eax,r9d','sub',('eax','r9d'),end_addr=3)
store=g.NativeInsn(3,'mov DWORD PTR [rbx+0x38],eax','mov',('DWORD PTR [rbx+0x38]','eax'),end_addr=6)
lines=[];g.append_remaining_count(lines,sub,('X86_R15','X86_RBP','X86_RAX','X86_R9'),store)
body='\n'.join(lines)
c=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t __u32;
#define X86_R15 0
#define X86_RBP 1
#define X86_RAX 2
#define X86_R9 3
#define X86_RBX 4
#define X86_WIDTH_32 4
static uint64_t regs[5];
static uint32_t flag_lhs,flag_amount,flag_result;
struct context {unsigned char bytes[64];};
#define X86_SIM_L_READ_REG(n) regs[n]
#define X86_SIM_L_WRITE_REG_WIDTH(n,v,w) (regs[n]=(uint32_t)(v))
#define X86_SIM_L_SET_SUB_FLAGS(l,a,r,w) (flag_lhs=(l),flag_amount=(a),flag_result=(r))
static void x86_sim_inline_store_dword_value(struct context **c,int base,int src,uint64_t off,uint32_t value){
 assert(base==X86_RBX && src==X86_RAX && off==56);
 memcpy((*c)->bytes+off,&value,4);
}
static void transformed(struct context *__x86_inline_bindings){
BODY
}
int main(void){
 uint32_t counts[]={0,1,2,4095,4096,4097,0x7fffffff,0x80000000,0xfffffffe,0xffffffff};
 unsigned cases=0;
 for(unsigned a=0;a<10;a++)for(unsigned b=0;b<10;b++)for(unsigned iterations=0;iterations<3;iterations++){
  uint32_t old=counts[a],n=counts[b],native=old;
  struct context actual,expect;memset(&actual,0xa5,sizeof actual);
  memcpy(actual.bytes+56,&old,4);expect=actual;
  for(unsigned k=0;k<iterations;k++){
   uint32_t amount=(n<native?n:native)+(n<native);
   uint32_t next=native-amount;
   regs[X86_R15]=n;regs[X86_RBP]=native;regs[X86_RAX]=native;regs[X86_R9]=amount;
   transformed(&actual);
   assert(flag_lhs==native && flag_amount==amount && flag_result==next);
   assert(regs[X86_RAX]==next && next<=native);
   native=next;
  }
  memcpy(expect.bytes+56,&native,4);
  assert(!memcmp(&actual,&expect,sizeof actual));cases++;
 }
 printf("%u native-byte/register/flag cases, including zero iterations\n",cases);
}
'''.replace('BODY',body)
p=scratch/'count-semantics.c';p.write_text(c)
subprocess.run(['gcc','-O2','-std=c11',str(p),'-o',str(scratch/'count-semantics')],check=True,stdin=subprocess.DEVNULL)
result=subprocess.run([str(scratch/'count-semantics')],check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL)
(raw/'count-semantics.log').write_text(result.stdout);print(result.stdout.strip())
