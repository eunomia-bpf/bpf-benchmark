from pathlib import Path
import subprocess,sys
w=Path(sys.argv[1]);scratch=Path('/var/tmp/kprog-tmp/xframe109/unit');scratch.mkdir(parents=True,exist_ok=True)
import importlib.util,types
sys.path.insert(0,str(w/'kprog/x86/micro-prog'))
spec=importlib.util.spec_from_file_location('finite_store',w/'kprog/x86/micro-prog/generate_micro_sim_proofs.py')
gen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=gen;spec.loader.exec_module(gen)
regs=(*dict.fromkeys(v[0] for v in gen.REGS.values()),'X86_XMM0')
def state(sp):
 aliases=[None]*len(regs);aliases[regs.index('X86_RSP')]=sp
 return types.SimpleNamespace(aliases=aliases)
cases=[]
for width,dst,src in [(1,'BYTE','r12b'),(2,'WORD','r12w'),(4,'DWORD','r12d')]:
 insn=gen.NativeInsn(0x100,'partial source store','mov',(dst+' PTR [rsp]',src))
 lines=gen.fixed_partial_stack_store(insn,[state(at-64) for at in range(65-width)],64)
 cases.append('case '+str(width)+': {\n'+'\n'.join(lines)+'\nbreak; }')
dispatch='switch(width) {\n'+'\n'.join(cases)+'\n}'

h=(w/'kprog/x86/x86_sim_local_bpf.h').read_text()
fragment=h[h.index('#define X86_SIM_L_STACK_INDEX('):h.index('/* Bytes below the current native SP')]
m=(w/'kprog/verifier_range_shaping.h').read_text()
metadata=m[m.index('struct x86_sim_stack_value'):m.index('#define X86_SIM_L_STACK_VALUES_ERASE_BYTES')]
source = r'''#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint16_t __u16; typedef uint8_t __u8;
#define X86_SIM_STACK_BYTES 64
#define X86_WIDTH_8 1U
#define X86_WIDTH_16 2U
#define X86_WIDTH_32 4U
#define X86_WIDTH_64 8U
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_STACK_SP() task_sp
#define X86_SIM_L_READ_REG(R) value
static __s64 task_sp;
#define X86_SIM_L_UNSPECIFIED() 0ULL
#define KPROG_X86_STACK_WORDS(N) (((N)+7)/8)
static __u64 x86_width_mask(unsigned width) {return ~0ULL >> (64-8*width);}
union x86_sim_stack_mem { __u8 b[64]; __u16 w[32]; __u32 d[16]; __u64 q[8]; };
''' + ''.join('#include "'+str(w/'kprog/formal/generated'/name)+'"\n' for name in ('x86_stack_index.h','x86_stack_arm.h','x86_stack_write_lanes.h','x86_stack_arena.h')) + metadata + fragment + r'''
int main(void) {
 unsigned cases=0;
 for(unsigned width=1;width<=4;width*=2) for(unsigned at=0;at+width<=64;++at)
 for(unsigned sample=0;sample<37;++sample) for(unsigned fixed=0;fixed<3;++fixed) {
  union x86_sim_stack_mem __x86_stack_mem;
  X86_SIM_L_DECLARE_STACK_VALUES();
  unsigned char expected[64];
  for(unsigned i=0;i<64;++i) __x86_stack_mem.b[i]=expected[i]=(i*17+sample);
  for(unsigned i=0;i<8;++i) { X86_SIM_L_SV_TAG_SET(i,6); X86_SIM_L_SV_PTR(i)=(void *)(uintptr_t)(0x1000+i*8); }
  __u64 value=0xfedcba9876543210ULL ^ ((__u64)sample*0x1122334455ULL);
  task_sp=(__s64)at-64;
  if(fixed==2) { FINITE_DISPATCH }
  else {
  X86_SIM_L_STACK_VALUES_ERASE(at,width);
  if(fixed) { X86_SIM_L_STACK_WRITE_OWNED((__s64)at-64,width,value); }
  else { X86_SIM_L_STACK_WRITE_RAW((__s64)at-64,width,value); }
  }
  for(unsigned i=0;i<width;++i) expected[at+i]=value>>(8*i);
  if(memcmp(expected,__x86_stack_mem.b,64)) return 1;
  for(unsigned i=0;i<8;++i) {
   unsigned touched=i*8<at+width && i*8+8>at;
   if(X86_SIM_L_SV_TAG_GET(i)!=(touched?0:6)) return 2;
   if(X86_SIM_L_SV_PTR(i)!=(touched?0:(void *)(uintptr_t)(0x1000+i*8))) return 3;
  }
  ++cases;
 }
 printf("partial byte and pointer representation cases: %u\n",cases);return 0;
}
'''
source=source.replace('FINITE_DISPATCH',dispatch)
p=scratch/'partial.c';p.write_text(source)
subprocess.run(['cc','-std=gnu11','-O2','-Wno-unknown-pragmas',str(p),'-o',str(scratch/'partial')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([str(scratch/'partial')],check=True,stdin=subprocess.DEVNULL)
