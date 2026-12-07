from pathlib import Path
import sys,types,subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper234');R=Path('/workspaces/kprog-raw/copyhelper234');sys.path.insert(0,str(W/'kprog'))
import verifier_shaping as s
isa=types.SimpleNamespace(reg_info=lambda op:('DST',64,0),append_step=lambda lines,insn:None)
lines=[];s.append_x86_bounded_pair_cursor(lines,types.SimpleNamespace(addr=0x10b0,operands=['r15']),{'fields':{'remaining':-192,'base':-232},'bound':4096},isa=isa,copy_cursor=True)
body='\n'.join(lines);(R/'cursor-emission.txt').write_text(body+'\n')
start=body.index('\t\t\tasm volatile(');end=body.index('\n',start)
body=body[:start]+'\t\t\tpointer=(char*)pointer+remaining;'+body[end:]
prefix=r"""
#include <stdint.h>
#include <stdio.h>
typedef uint32_t __u32;typedef uint64_t __u64;typedef unsigned char __u8;
#define __BPF__ 1
#define X86_WIDTH_32 32
#define X86_WIDTH_64 64
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_L_STACK_READ(a,b) rem
#define X86_SIM_L_STACK_INDEX(a) (a)
#define X86_SIM_L_STACK_VALUES_READ(a,b) cell
#define X86_SIM_L_REG_TAG(a) tag_in
#define X86_SIM_L_REG_VALUE(a) cursor
#define KPROG_PTR_ADD64_BITS(p,n) ((void*)((uintptr_t)(p)+(n)))
#define X86_SIM_L_STORE_REG_CELL(a,p,t) (stored=(p))
struct x86_sim_stack_value {void *pointer;__u8 tag;};
static int one(unsigned rem,unsigned saved_tag,unsigned tag_in){
 char storage[8200];void *base=storage+16,*cursor=storage+16+rem,*stored=cursor;
 struct x86_sim_stack_value cell={saved_tag?base:0,saved_tag};
 struct x86_sim_stack_value __x86_pair_copy_base_10b0=cell;
 __u32 __x86_pair_remaining_10b0=0;__u32 __x86_pair_copy_remaining_10b0=0;void *__x86_pair_copy_cursor_10b0=0;
"""
ending=r"""
 if ((uintptr_t)__x86_pair_copy_cursor_10b0+__x86_pair_copy_remaining_10b0!=(uintptr_t)cursor || stored!=cursor) return 1;
 for (unsigned off=0;off+rem+8<=4096;off+=8)
   if ((uintptr_t)__x86_pair_copy_cursor_10b0+((__x86_pair_copy_remaining_10b0+off)%4089U) != (uintptr_t)base+rem+off) return 1;
 return 0;
}
int main(void){unsigned cases=0;for(unsigned rem=0;rem<=4096;rem++)for(unsigned saved=0;saved<3;saved++)for(unsigned tag=1;tag<3;tag++){
 if(one(rem,saved,tag)){printf("capture mismatch rem=%u saved=%u tag=%u\n",rem,saved,tag);return 1;}cases++;}
 printf("cursor capture cases=%u; matching and differing domains preserve live cursor bits and every combined copy address\n",cases);}
"""
(R/'cursor-test.c').write_text(prefix+body+ending)
subprocess.run(['cc','-O2',str(R/'cursor-test.c'),'-o','/var/tmp/kprog-tmp-copyhelper234-test'],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['/var/tmp/kprog-tmp-copyhelper234-test'],check=True,stdin=subprocess.DEVNULL)
