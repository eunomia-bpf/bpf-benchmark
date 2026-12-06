import sys,importlib.util,subprocess,json
from pathlib import Path
from types import SimpleNamespace as NS
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper168');R=Path('/workspaces/kprog-raw/copyhelper168')
sys.path.insert(0,str(W/'kprog'))
from verifier_shaping import append_x86_bounded_pair_cursor
lines=[]
append_x86_bounded_pair_cursor(lines,NS(addr=0x10b0,operands=['rcx','slot']),dict(fields=dict(base=-232,remaining=-192),bound=4096),isa=NS(append_step=lambda ls,i:None,reg_info=lambda op:('X86_RCX',64,0)))
body='\n'.join(lines)
body=body.replace('#if defined(__bpf__) || defined(__BPF__)','').replace('#endif','')
source=r"""
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#include "/var/tmp/kprog-worktrees/kprog-copyhelper168/kprog/formal/generated/ptr_add.h"
#define X86_RCX 0
#define X86_WIDTH_32 4
#define X86_WIDTH_64 8
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_STACK 4
#define X86_SIM_LOCAL_BPF_H
#include "/var/tmp/kprog-worktrees/kprog-copyhelper168/kprog/verifier_range_shaping.h"
#undef X86_SIM_L_STACK_VALUES_READ
#define X86_SIM_L_STACK_ADD_NATIVE_BASE(v) ((v)+=nativebase)
static __u64 rawbase,remaining,nativebase=0x100000,output;
static __u8 cursor_tag,output_tag;
static struct x86_sim_stack_value input_saved;
#define __x86_native_stack_base nativebase
#define X86_SIM_L_STACK_READ(o,w) ((o)==-232?rawbase:remaining)
#define X86_SIM_L_STACK_INDEX(o) (o)
#define X86_SIM_L_STACK_VALUES_READ(o,w) input_saved
#define X86_SIM_L_REG_TAG(r) cursor_tag
#define X86_SIM_L_STORE_REG_CELL(r,p,t) do {output=(__u64)(uintptr_t)(p);output_tag=(t);}while(0)
static __u64 x86_sign_extend(__u64 v, unsigned w) { unsigned bits=w*8; return (__u64)((int64_t)(v << (64-bits)) >> (64-bits)); }
#define X86_OP_MOV_LOAD 1
#define X86_OP_MOVSX_LOAD 2
static void emitted(void) { __u32 __x86_pair_remaining_10b0;
"""+body+r"""
}
int main(void) {
 unsigned n=0;
 __u64 values[]={0,1,0x12340000,UINT64_MAX-4096,UINT64_MAX};
 for(unsigned b=0;b<5;b++)for(unsigned st=0;st<=9;st++)for(unsigned ct=0;ct<=9;ct++)for(unsigned r=0;r<=4096;r++){
  input_saved.tag=st;input_saved.pointer=(void*)(uintptr_t)values[b];
  rawbase=values[b]+(st==4?nativebase:0);remaining=r;cursor_tag=ct;
  emitted();
  assert(output+(ct==4?nativebase:0)==rawbase+remaining);assert(output_tag==ct);n++;
 }
 printf("%u representation/offset cases passed\n",n);
}
"""
source=source.replace('typedef uint8_t __u8;','typedef uint8_t __u8;')
p=Path('/var/tmp/kprog-tmp/copyhelper166/pointer_cases.c');p.write_text(source)
subprocess.run(['cc','-std=gnu11','-O2',str(p),'-o',str(p.with_suffix(''))],check=True,stdin=subprocess.DEVNULL)
r=subprocess.run([str(p.with_suffix(''))],check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/'pointer-cases.json').write_text(json.dumps(dict(cases=5*10*10*4097,result=r.stdout.strip()),indent=2)+'\n');print(r.stdout.strip())
