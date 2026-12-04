from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper30');R=Path('/workspaces/kprog-raw/copyhelper30');S=Path('/var/tmp/kprog-tmp/copyhelper30/semantics');S.mkdir(parents=True,exist_ok=True)
p='kprog/arm64/arm64_sim_local_bpf.h';old=subprocess.check_output(['git','-C',str(W),'show','dca5f7ff8c:'+p],text=True);new=(W/p).read_text()
def macro(s,name):
 lines=s.splitlines();i=next(i for i,l in enumerate(lines) if l.startswith('#define '+name+'('));j=i
 while lines[j].endswith(chr(92)):j+=1
 return '\n'.join(lines[i:j+1])+'\n'
names=['ARM64_SIM_L_MATERIALIZE_INTO','ARM64_SIM_L_WRITE_REG_WIDTH','ARM64_SIM_L_WRITE_REG_PTR_TAG','ARM64_SIM_L_CLEAR_READ_DEST']
c=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_WIDTH_64 8
#define ARM64_WIDTH_32 4
#define ARM64_WIDTH_16 2
#define ARM64_WIDTH_8 1
#define ARM64_OP_LOAD 31
#define ARM64_SP 31
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_RETURN 2
#define KPROG_ARM64_GPR_COUNT 31
#define KPROG_ARM64_GPR_CELL(R) (R)
#define KPROG_ARM64_REG_WRITABLE(R) ((R)<31)
#define KPROG_ARM64_WRITE_ARM(N) (N)
#define KPROG_ARM64_WRITE_ARM_NARROW 1
#define KPROG_ARM64_APPLY_WIDTH(V,W) ((V)&((W)==8?UINT64_MAX:((1ULL<<((W)*8))-1)))
struct state { union { __u64 x;void *ptr; } regs[31]; __u8 tags[31];__s64 sp;unsigned events,reads,releases; } state;
#define __a64_sp state.sp
static typeof(state.regs[0]) *__a64_cells[31];static __u8 *__a64_tag_cells[31];
static unsigned fault,tag; static __u64 value,payload;
#define ARM64_SIM_L_STACK_BASE_INTO(O) ((O)=0x100000ULL)
#define ARM64_SIM_L_RETURN_BASE_INTO(O) ((O)=0x200000ULL)
#define ARM64_SIM_L_STACK_RELEASE(O) ((void)(O),state.releases++)
#define ARM64_SIM_L_READ_FAULT_CALL_INTO(O,...) ((O)=fault)
#define ARM64_SIM_L_WRITEBACK_OVERLAP(...) (state.events+=1)
#define ARM64_SIM_L_MEM_PRE(...) (state.events+=2)
#define ARM64_SIM_L_MEM_POST(...) (state.events+=4)
#define ARM64_SIM_L_MEM_READ_INTO(O,...) ((O)=value,state.reads++)
#define ARM64_SIM_L_MEM_READ_TAG_INTO(O,...) ((O)=tag)
#define ARM64_SIM_L_MEM_PAYLOAD_INTO(O,B,I,A,M,E,V,T) ((O)=((T)==ARM64_SIM_TAG_STACK||(T)==ARM64_SIM_TAG_RETURN?payload:(V)))
#define ARM64_SIM_L_UNSUPPORTED_OPCODE() abort()
#define KPROG_ARM64_LOAD_TAG_PRESERVE_INTO(O,OP,T,W,U) ((O)=((W)==8&&(T)!=0))
'''
for name in names:c+=macro(old,name)
c+=macro(old,'ARM64_SIM_L_LOAD_STEP').replace('ARM64_SIM_L_LOAD_STEP(','before(')
c+=macro(new,'ARM64_SIM_L_LOAD_STEP').replace('ARM64_SIM_L_LOAD_STEP(','after(')
c+=r'''
int main(void){unsigned cases=0;unsigned widths[]={1,2,4,8};__u64 values[]={0,1,255,256,65535,65536,0xffffffffULL,0x100000000ULL,0x8000000000000000ULL,UINT64_MAX};
for(unsigned i=0;i<31;i++){__a64_cells[i]=&state.regs[i];__a64_tag_cells[i]=&state.tags[i];}
for(unsigned wi=0;wi<4;wi++)for(unsigned dst=0;dst<33;dst++)for(tag=0;tag<16;tag++)for(fault=0;fault<2;fault++)for(unsigned vi=0;vi<10;vi++){
 memset(&state,0x5a,sizeof(state));state.events=state.reads=state.releases=0;value=values[vi];payload=values[9-vi];struct state initial=state;
 before(31,dst,0,0,0,0,widths[wi]);struct state expected=state;state=initial;
 after(31,dst,0,0,0,0,widths[wi]);if(memcmp(&state,&expected,sizeof(state))){fprintf(stderr,"mismatch w=%u dst=%u tag=%u fault=%u vi=%u\n",widths[wi],dst,tag,fault,vi);return 1;}cases++;
}printf("%u full-width load routing cases passed: widths, destinations, tags, faults, payloads, reads, writeback and release effects\n",cases);}
'''
(S/'check.c').write_text(c);subprocess.run(['cc','-O2','-Wall',str(S/'check.c'),'-o',str(S/'check')],stdin=subprocess.DEVNULL,check=True);subprocess.run([str(S/'check')],stdin=subprocess.DEVNULL,check=True)
