from pathlib import Path
import sys,subprocess,json
sys.path[:0]=['kprog','kprog/arm64/micro-prog']
import generate_micro_sim_proofs as isa
from verifier_shaping import Arm64CallReturnShaping
R=Path('/workspaces/kprog-raw/copyhelper/round4')
lines=[];i=isa.NativeInsn(0,'bl',('0',),'bl 0 <memset>','memset')
Arm64CallReturnShaping(isa).append_insn(lines,i,{0,4},4,None,{}, {})
body='\n'.join(lines)
pre='''#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define __bpf__ 1
#define ARM64_X0 0
#define ARM64_X1 1
#define ARM64_X2 2
#define ARM64_SIM_TAG_MAP_VALUE 3
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_A64_LINK(X) ((void)0)
#define ARM64_SIM_L_READ_REG(R) ((R)==2 ? length : (R)==1 ? byte : 0)
#define ARM64_SIM_L_READ_REG_PTR(R) (destination)
#define ARM64_SIM_L_REG_TAG(R) (tag_value())
static volatile unsigned current_tag=3;
static __attribute__((noinline)) unsigned tag_value(void) {return current_tag;}
#define ARM64_SIM_L_MEMORY_TAG_TRANSFER(D,T,S,U,L,C) (++tags)
#define ARM64_SIM_L_HELPER_CLOBBERS() (++clobbers)
#define ARM64_SIM_LIBC_MEMSET() do { memset(destination,byte,length); ++fallbacks; ++tags; ++clobbers; } while(0)
static unsigned tags, clobbers, helpers, fallbacks;
static int bpf_probe_read_kernel(void *d,unsigned n,const void *s) {++helpers;memcpy(d,s,n);return 0;}
'''
variants=[]
for name,defs in [('bounded','unsigned length = n & 4095U; unsigned byte = 0;'),('fixed','unsigned length = 4096; unsigned byte = 0;'),('nonzero','unsigned length = n & 4095U; unsigned byte = 0xa5;'),('unbounded','unsigned length = n; unsigned byte = 0;')]:
 variants.append('static __attribute__((noinline)) void '+name+'(void *destination,unsigned n) {\n'+defs+'\n'+body+'\n}\n')
post='''int main(void) {
 unsigned cases=0;
 for(unsigned tagcase=0;tagcase<2;tagcase++)for(unsigned kind=0;kind<4;kind++)for(unsigned n=0;n<=4097;n++) {
  current_tag=tagcase ? 2 : 3;
  unsigned char data[4100];memset(data,0x55,sizeof(data));
  tags=clobbers=helpers=fallbacks=0;
  switch(kind) {case 0:bounded(data+2,n);break;case 1:fixed(data+2,n);break;case 2:nonzero(data+2,n);break;case 3:unbounded(data+2,n);break;}
  unsigned len=kind==1 ? 4096 : kind==3 ? n : n & 4095;
  for(unsigned j=0;j<4100;j++)assert(data[j]==(j>=2 && j<2+len ? (kind==2 ? 0xa5 : 0) : 0x55));
  assert(tags==1 && clobbers==1);
  if(current_tag!=3)assert(helpers==0 && fallbacks==1);else if(kind<2)assert(helpers==(len!=0) && fallbacks==0);else if(kind==2 || n>4096)assert(helpers==0 && fallbacks==1);else assert(fallbacks==1 || helpers==(len!=0));
  cases++;
 }
 printf("%u zero-fill and retained-fill cases passed: bytes, suffix, tags, clobbers, selected helper and zero length\\n",cases);
}'''
(R/'fill-check.c').write_text(pre+'\n'.join(variants)+post)
subprocess.run(['/usr/lib/llvm-18/bin/clang','-O2','-Wall','-Werror',str(R/'fill-check.c'),'-o','/var/tmp/kprog-tmp/copyhelper4/fill-check'],check=True)
p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper4/fill-check'],capture_output=True,text=True,check=True)
(R/'fill-check.log').write_text(p.stdout);print(p.stdout,end='')
# Distinguish a first-zero copy and a per-byte recovered fault from a bulk read.
cases=[]
for source,fault in [(bytes([65,0,66,67]),None),(bytes([65,66,67,68]),2)]:
 old=bytearray([0x55]*4)
 for at,b in enumerate(source):
  if at==fault:b=0
  old[at]=b
  if not b:break
 bulk=source if fault is None else bytes(4)
 assert old!=bulk
 cases.append(dict(source=list(source),fault_index=fault,byte_loop=list(old),bulk_helper=list(bulk)))
(R/'copy-counterexamples.json').write_text(json.dumps(cases,indent=2)+'\n')
print('2 bulk-copy equivalence counterexamples recorded')
