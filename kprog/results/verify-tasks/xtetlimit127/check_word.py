from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/xtetlimit127');W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit127')
def macro(file,name):
 lines=(W/file).read_text().splitlines();at=next(i for i,l in enumerate(lines) if l.startswith('#define '+name+'('));end=at
 while lines[end].endswith('\\'):end+=1
 return '\n'.join(lines[at:end+1])+'\n'
text=Path('/var/tmp/kprog-tmp/xtetlimit127/render.c').read_text();a=text.index('x86_l_216d:');b=text.index('x86_l_',a+10);route=text[a:b];route=route[route.index('\tdo {'):]
header=macro('kprog/x86/x86_sim_local_bpf.h','X86_SIM_L_EXEC_MOV_LOAD')+macro('kprog/verifier_range_shaping.h','X86_SIM_L_SAVED_NARROW_INTO')
(R/'word_handler.h').write_text(header)
c=r'''
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint8_t __u8;
struct x86_sim_stack_value {void *pointer; __u8 tag;};
#define X86_R9 0
#define X86_R10 1
#define X86_RCX destination
#define X86_RSP 4
#define X86_WIDTH_32 4
#define X86_WIDTH_64 8
#define X86_OP_MOV_LOAD 0
#define X86_OP_MOVSX_LOAD 1
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_TAG_STACK 4
#define X86_SIM_TAG_SPILLED_SCALAR 9
#define X86_SIM_TAG_SPILLED_U8 10
#define X86_SIM_TAG_ABI 1
#define KPROG_X86_MOV_LOAD_ARM_ABI_PTR 1
#define KPROG_X86_MEM_SRC_STACK 1
#define KPROG_X86_MEM_SRC_ABI_PTR_LOAD 2
#define KPROG_ABI_KIND_SKB 1
static __u64 values[3]; static unsigned tag,destination,reads,recovered;
static unsigned char bytes[128];
static __u64 load_word(void *base,__s64 off){__u32 value;memcpy(&value,(char*)base+off,4);reads++;return value;}
#define X86_SIM_L_READ_REG(R) values[R]
#define X86_SIM_L_REG_VALUE(R) ((void*)(uintptr_t)values[R])
#define X86_SIM_L_READ_REG_PTR(R) X86_SIM_L_REG_VALUE(R)
#define X86_SIM_L_REG_TAG(R) tag
#define KPROG_X86_REG_PRESENT(R) 1
#define X86_SIM_L_READ_RECOVERY_MEM(B,D,A,I) (recovered?(values[D]=0,1):0)
#define X86_SIM_L_MOV_LOAD_SELECTORS(...) __u8 __x86_l_write_width=4,__x86_l_mem_width=4,__x86_l_arm=0
#define X86_SIM_L_MEM_OFFSET(A,I) ((__s64)((__u64)(I)+values[1]))
#define X86_SIM_L_BARRIER_VAR(V) ((void)0)
#define X86_MEM_AUX(I,S) 0
#define X86_MEM_AUX_INDEX(A) 1
#define X86_REG_NONE 255
#define x86_simm(I) ((__s64)(I))
#define KPROG_PTR_ADD64_BITS(B,O) ((void*)((uintptr_t)(B)+(__u64)(O)))
#define __x86_sim_abi_kind 0
#define X86_SIM_L_LIVE_XDP() 0
#define X86_SIM_L_MEM_READ_SRC(...) 0
#define X86_SIM_L_NATIVE_DATA_LOAD_TAGGED_INTO(O,B,F,W,T) ((O)=load_word(B,F))
#define X86_SIM_L_FIXED_LOAD_TAGGED_INTO(O,B,F,W,T) ((O)=load_word(B,F))
#define X86_SIM_L_FIXED_LOAD_RAW(B,F,W,T) load_word(B,F)
#define X86_SIM_L_SKB_READ_INTO(...) assert(0)
#define X86_SIM_L_SKB_OFFSET(...) 0
#define KPROG_ABI_LOAD_TAG_INTO(...) assert(0)
#define X86_SIM_L_XDP_READ_INTO(...) assert(0)
#define X86_SIM_L_XDP_OFFSET(...) 0
#define X86_SIM_L_STACK_READ(...) (assert(0),0)
#define X86_SIM_L_SOURCE_SCALAR_WORD() 0
#define X86_SIM_L_STACK_SCALAR_RESTORE_INTO(...) assert(0)
#define X86_SIM_L_STACK_INDEX(O) (O)
#define X86_SIM_L_STACK_VALUES_READ(...) ((struct x86_sim_stack_value){0})
#define x86_sign_extend(V,W) (V)
#define X86_SIM_L_WRITE_REG_PTR_TAG(...) assert(0)
#define X86_SIM_L_WRITE_REG_WIDTH(R,V,W) (values[R]=(__u32)(V))
#include "word_handler.h"
int main(void){
 const __u32 inputs[]={0,1,0x7fffffff,0x80000000,0xffffffff};unsigned cases=0;
 for(tag=0;tag<=6;tag+=6)for(destination=0;destination<3;destination++)
 for(unsigned x=0;x<5;x++)for(unsigned offset=0;offset<=32;offset+=8)for(recovered=0;recovered<2;recovered++){
   memset(bytes,0,sizeof(bytes));memcpy(bytes+8+offset,&inputs[x],4);
   __u64 initial[3]={(uintptr_t)bytes,offset,UINT64_MAX},expected[3];
   memcpy(values,initial,sizeof(values));reads=0;
   X86_SIM_L_EXEC_MOV_LOAD(X86_OP_MOV_LOAD,destination,0,X86_WIDTH_32,0,8);
   memcpy(expected,values,sizeof(values));unsigned ordinary_reads=reads;
   memcpy(values,initial,sizeof(values));reads=0;
   ROUTE
   assert(!memcmp(values,expected,sizeof(values)));assert(reads==ordinary_reads);assert(reads==!recovered);cases++;
 }
 printf("ordinary and narrow indexed MOV32 agree: %u cases including scalar/map tags, recovery, destination aliases and high words\n",cases);
}
'''.replace('ROUTE',route)
(R/'word_cases.c').write_text(c)
r=subprocess.run(['cc','-O2','-Wall','-Wno-unused-variable','-Wno-maybe-uninitialized','-I'+str(R),str(R/'word_cases.c'),'-o','/var/tmp/kprog-tmp/xtetlimit127/word_cases'],capture_output=True,text=True)
(R/'word-build.log').write_text(r.stdout+r.stderr)
if r.returncode:print(r.stderr[-2500:]);raise SystemExit(r.returncode)
r=subprocess.run(['/var/tmp/kprog-tmp/xtetlimit127/word_cases'],capture_output=True,text=True);(R/'word-cases.log').write_text(r.stdout+r.stderr);print(r.stdout+r.stderr);r.check_returncode()
