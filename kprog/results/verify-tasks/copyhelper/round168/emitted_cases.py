import sys,json,subprocess
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper168/kprog')
from verifier_shaping import append_x86_byte_copy_pair
r=Path('/workspaces/kprog-raw/copyhelper168');scratch=Path('/var/tmp/kprog-tmp/copyhelper168')
lines=[];isa=SimpleNamespace(append_step=lambda lines,i,indent='':lines.append(indent+'fallback();'))
append_x86_byte_copy_pair(lines,(0x125b,'SRC','DST','INDEX','VALUE',None,None),isa=isa,source_address='KPROG_PTR_ADD64_BITS(base, 4095ULL)')
body='\n'.join(lines).replace('#if defined(__bpf__) || defined(__BPF__)','').replace('#endif','')
source=r'''
#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64;
enum {SRC,DST,INDEX,VALUE};
#define X86_SIM_TAG_MAP_VALUE 1
#define X86_WIDTH_8 8
#define X86_WIDTH_32 32
static __u64 regs[4],read_address,write_address,write_value,reads,writes;
#define X86_SIM_L_REG_TAG(r) X86_SIM_TAG_MAP_VALUE
#define X86_SIM_L_READ_REG(r) regs[r]
#define X86_SIM_L_READ_REG_PTR(r) ((void *)(uintptr_t)regs[r])
#define X86_SIM_L_WRITE_REG_WIDTH(r,v,w) (regs[r]=(uint32_t)(v))
#define KPROG_PTR_ADD64_BITS(p,o) ((void *)(uintptr_t)((uint64_t)(uintptr_t)(p)+(uint64_t)(o)))
static __u64 load(void *p){read_address=(uintptr_t)p;reads++;return 0x7f;}
static void store(void *p,__u64 value){write_address=(uintptr_t)p;write_value=value;writes++;}
#define KPROG_X86_MEM_LOAD(p,w) load(p)
#define KPROG_X86_MEM_STORE(p,w,v) store(p,v)
static void fallback(void){assert(0);}
static void emitted(void *base){
''' + body + r'''
x86_l_125b:;
}
int main(void){
 uint64_t bases[]={0,1,4095,UINT64_C(1)<<63,UINT64_MAX-4095,UINT64_MAX};
 unsigned cases=0;
 for(unsigned remaining=0;remaining<=4096;remaining++){
  unsigned count=remaining?((4096-remaining)&4095):0;
  if(!(count&1))continue;
  unsigned index=count&~1U;
  for(unsigned b=0;b<6;b++){
   uint64_t base=bases[b];
   regs[SRC]=base+remaining;regs[DST]=base+8192;regs[INDEX]=index;
   reads=writes=0;emitted((void *)(uintptr_t)base);
   assert(read_address==base+remaining+index);
   assert(write_address==regs[DST]+index);
   assert(reads==1&&writes==1&&write_value==0x7f&&regs[VALUE]==0x7f);
   assert(regs[INDEX]==index&&regs[SRC]==base+remaining);cases++;
  }
 }
 printf("{\"emitted_cases\":%u,\"result\":true}\n",cases);
}
'''
(r/'emitted-cases.c').write_text(source)
exe=scratch/'emitted-cases'
subprocess.run(['cc','-O2','-Wall','-Wextra',str(r/'emitted-cases.c'),'-o',str(exe)],stdin=subprocess.DEVNULL,check=True)
p=subprocess.run([str(exe)],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
(r/'emitted-cases.json').write_text(p.stdout);print(p.stdout.strip());exe.unlink()
