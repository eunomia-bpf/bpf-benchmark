from pathlib import Path
import subprocess
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper32');r=Path('/workspaces/kprog-raw/copyhelper32');p=w/'kprog/arm64/arm64_sim_local_bpf.h';s=p.read_text();s=s.replace('switch (SOURCE) {','switch ((BASE) == ARM64_SIM_L_KNOWN_NONSTACK_BASE && (SOURCE) == KPROG_ARM64_MEM_SRC_STACK ? KPROG_ARM64_MEM_SRC_NORMAL_LOAD : (SOURCE)) {',1);p.write_text(s)
old=subprocess.check_output(['git','-C',str(w),'show','71d065850f:kprog/arm64/arm64_sim_local_bpf.h'],text=True)
def macro(text,name,new):
 lines=text[text.index('#define '+name+'('):].splitlines(); out=[]
 for line in lines:
  out.append(line)
  if not line.endswith(chr(92)):break
 return '\n'.join(out).replace('#define '+name+'(', '#define '+new+'(',1)+'\n'
c='''#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SP 31
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE 5
#define KPROG_ARM64_MEM_SRC_STACK 1
#define KPROG_ARM64_MEM_SRC_ABI_PTR_LOAD 2
#define KPROG_ARM64_MEM_SRC_RELOC_PTR 3
#define KPROG_ARM64_MEM_SRC_NORMAL_LOAD 0
#define KPROG_ARM64_MEM_BASE_SRC_SP_REGISTER 1
#define KPROG_ARM64_MEM_WRITE_ARM_STACK 1
#define KPROG_ABI_KIND_SKB 2
#define ARM64_SIM_TAG_ABI 3
static unsigned tag, __a64_sim_abi_kind; static __s64 __a64_sp; static __u64 raw,trace;
#define mark(N) (trace=trace*131+(N))
#define KPROG_ARM64_MEM_BASE_SRC(S) (S)
#define KPROG_ARM64_MEM_WRITE_ARM(S,T) ((S)||(T)==4)
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) (mark(1),(O)=(void *)(uintptr_t)raw)
#define ARM64_SIM_L_STACK_READ_INTO(O,A,W) (mark(2),(O)=(__u64)(A)^(W))
#define ARM64_SIM_L_LOAD_PTR_AT_INTO(O,P,A) (mark(3),(O)=(void *)((uintptr_t)(P)+(A)))
#define KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(O,P,A,W) (mark(4),(O)=((uintptr_t)(P)+(A))^(W))
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() mark(5)
#define ARM64_SIM_L_SKB_WRITE(B,A,W,V) (mark(6),mark((__u64)(A)^(W)^(V)))
#define ARM64_SIM_L_STACK_WRITE_TAG(A,W,V,T) (mark(7),mark((__u64)(A)^(W)^(V)^(T)))
#define ARM64_SIM_L_STORE_ADDR(A,W,V) (mark(8),mark((uintptr_t)(A)^(W)^(V)))
'''
for name,short in [('ARM64_SIM_L_MEM_READ_DISPATCH_INTO','READ'),('ARM64_SIM_L_MEM_WRITE_AT','WRITE')]:
 c+=macro(old,name,'OLD_'+short)+macro(s,name,'NEW_'+short)
c+='''int main(void) { unsigned count=0; for(unsigned base=5;base<=6;base++) for(tag=0;tag<16;tag++) for(unsigned src=0;src<16;src++) for(unsigned abi=0;abi<3;abi++) for(unsigned width=0;width<4;width++) for(unsigned a=0;a<6;a++) {
 if(base==5 && (src==1 || tag==4)) continue;
 raw=(__u64[]){0,1,4095,4096,0xffffffffffffffffULL,0x8000000000000000ULL}[a]; __a64_sim_abi_kind=abi; __a64_sp=-64;
 __s64 off=(__s64)(raw^0x1234); __u64 x,y,t;
 trace=0; OLD_READ(x,base,off,width,src); t=trace;
 trace=0; NEW_READ(y,base,off,width,src); if(x!=y || trace!=t) return 1;
 trace=0; OLD_WRITE(base,off,width,raw,tag); t=trace;
 trace=0; NEW_WRITE(base,off,width,raw,tag); if(trace!=t) return 2;
 count+=2;
 } printf("%u dispatch comparisons passed",count); putchar(10); }
'''
(r/'dispatch32.c').write_text(c)
subprocess.run(['cc','-O2','-Wall','-Wextra',str(r/'dispatch32.c'),'-o','/var/tmp/kprog-tmp/copyhelper32-dispatch'],check=True,capture_output=True)
p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper32-dispatch'],text=True,capture_output=True,check=True);(r/'dispatch-semantics32.txt').write_text(p.stdout);print(p.stdout.strip())
