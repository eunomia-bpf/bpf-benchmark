import importlib.util,subprocess,sys,json
from pathlib import Path
from types import SimpleNamespace
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper183');R=Path('/workspaces/kprog-raw/copyhelper183');S=Path('/var/tmp/kprog-tmp/copyhelper183/unit');S.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('cursor_shaping',W/'kprog/verifier_shaping.py');g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
class Isa:
 def append_step(self,lines,insn):lines.append('ROOT_LOAD();')
 def reg_info(self,operand):return ('X86_RCX',64,0)
lines=[];g.append_x86_bounded_pair_cursor(lines,SimpleNamespace(addr=0x10b0,operands=('rcx','source')),dict(fields=dict(remaining=-192,base=-232),bound=4096),isa=Isa(),capture_base='captured')
source=r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
#define __bpf__ 1
#define X86_RCX 1
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_TAG_SCALAR 0
struct x86_sim_stack_value { void *pointer; __u8 tag; };
static struct x86_sim_stack_value saved_input;
static __u64 cursor_input,remaining,flags;
static void *cell,*captured;
static __u8 cell_tag,input_tag;
static unsigned stores;
#define ROOT_LOAD() do {cell=(void *)(uintptr_t)cursor_input;cell_tag=input_tag;} while(0)
#define X86_SIM_L_STACK_READ(S,W) (remaining)
#define X86_SIM_L_STACK_INDEX(S) (S)
#define X86_SIM_L_STACK_VALUES_READ(S,W) (saved_input)
#define X86_SIM_L_REG_TAG(R) (cell_tag)
#define X86_SIM_L_REG_VALUE(R) (cell)
#define KPROG_PTR_ADD64_BITS(P,O) ((void *)((uintptr_t)(P)+(__u64)(O)))
#define X86_SIM_L_STORE_REG_CELL(R,P,T) do {cell=(P);cell_tag=(T);stores++;} while(0)
static void lower(void) { __u32 __x86_pair_remaining_10b0=0;
EMITTED
}
int main(void) {
 const __u64 bases[]={0,4096,UINT64_MAX-4095,UINT64_C(0x8123456789abcdef)};
 unsigned cases=0;
 for(unsigned a=0;a<3;a++)for(unsigned b=0;b<3;b++)
 for(unsigned k=0;k<4;k++)for(unsigned n=0;n<=4096;n++) {
  __u64 base=bases[k];remaining=n;cursor_input=base+n;
  input_tag=a;saved_input.tag=b;saved_input.pointer=(void *)(uintptr_t)base;
  flags=UINT64_C(0xdeadbeef);stores=0;captured=NULL;
  lower();
  if((uintptr_t)cell!=cursor_input || cell_tag!=a ||
     (uintptr_t)captured!=base || flags!=UINT64_C(0xdeadbeef) ||
     stores!=(b!=0 && a==b)) abort();
  cases++;
 }
 printf("%u cursor cases pass; equal and differing domains, modular endpoints, cell tags and flags\n",cases);
}
'''.replace('EMITTED','\n'.join(lines))
(S/'cursor.c').write_text(source)
subprocess.run(['cc','-std=gnu11','-O1','-g','-fsanitize=address,undefined',str(S/'cursor.c'),'-o',str(S/'cursor')],stdin=subprocess.DEVNULL,check=True)
result=subprocess.run([str(S/'cursor')],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
(R/'cursor-check.log').write_text(result.stdout+result.stderr);print(result.stdout.strip())
(R/'cursor-check.json').write_text(json.dumps({'cases':147492,'status':'passed','instrumentation':['address','undefined'],'source':str(S/'cursor.c'),'emitted_lines':lines},indent=2)+'\n')
