from pathlib import Path
import subprocess,json,re
W=Path('/var/tmp/kprog-worktrees/kprog-arange117');R=Path('/workspaces/kprog-raw/arange117');S=Path('/var/tmp/kprog-tmp/arange117')
s=(W/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
def macro(name):
 start=s.index('#define '+name+'(');lines=s[start:].splitlines();out=[]
 for line in lines:
  out.append(line)
  if not line.endswith('\\'):break
 return '\n'.join(out)+'\n'
source=r'''#include <stdint.h>
#include <assert.h>
#include <string.h>
#include <stdio.h>
typedef uint64_t __u64;typedef int64_t __s64;typedef unsigned char __u8;
enum { ARM64_SP=31, ARM64_SIM_TAG_SCALAR, ARM64_SIM_TAG_STACK, ARM64_SIM_TAG_ABI, ARM64_SIM_TAG_RELOC_ADDR, ARM64_SIM_TAG_RODATA_ADDR, ARM64_SIM_TAG_CODE, ARM64_SIM_TAG_PACKET, ARM64_SIM_TAG_PACKET_END, ARM64_SIM_TAG_MAP_PTR, ARM64_SIM_TAG_MAP_VALUE, KPROG_ARM64_MEM_SRC_NORMAL_LOAD, KPROG_ARM64_MEM_SRC_ABI_PTR_LOAD, KPROG_ABI_KIND_SKB, ARM64_SIM_ABI_KIND_RAW };
#define ARM64_SIM_L_KNOWN_NONSTACK_BASE (-1)
#define ARM64_SIM_L_REG_TAG_INTO(O,B) ((O)=tag)
#define ARM64_SIM_L_READ_REG_PTR_INTO(O,B) ((O)=(void *)(uintptr_t)base)
#define ARM64_SIM_L_READ_REG_RAW_INTO(O,B) ((O)=base)
#define ARM64_SIM_L_MEM_BASE_OFF_INTO(O,A,I,M) ((O)=read_index)
#define KPROG_ARM64_MEM_PREPOST_PRE_DELTA(A,I) 0
#define ARM64_SIM_L_UNSPECIFIED() ((choice >> choices++) & 1U)
static unsigned choices,choice;static uint64_t base;static uint32_t read_index;static unsigned char tag;
static const unsigned __a64_sim_is_xdp=0,__a64_sim_abi_kind=ARM64_SIM_ABI_KIND_RAW;
static void *__a64_sim_helper_ctx;
struct event {unsigned kind,width;uint64_t address;};static struct event events[6];static unsigned ne;
static uint64_t record(unsigned kind,uint64_t address,unsigned width){events[ne++]=(struct event){kind,width,address};return address^width;}
static uint64_t arm64_sim_bpf_probe_read_into(uint64_t *out,const void *b,int64_t off,unsigned char width){return *out=record(1,(uintptr_t)b+(uint64_t)off,width);}
static uint64_t arm64_sim_bpf_probe_load_into(uint64_t *out,uint64_t b,int64_t off,unsigned char width,void *dest){assert(!dest);return *out=record(2,b+(uint64_t)off,width);}
#define KPROG_ARM64_LOAD_BYTES_OFFSET_INTO(O,B,F,W) ((O)=record(3,(uintptr_t)(B)+(uint64_t)(F),(W)))
#define ARM64_SIM_L_MEM_READ_DISPATCH_INTO(O,B,F,W,T,S) ((O)=record(4,base+(uint64_t)(F),(W)))
'''
for name in ['ARM64_SIM_L_READ_FAULT_INTO','ARM64_SIM_L_TAG_KERNEL_MEMORY','ARM64_SIM_L_KERNEL_LOAD_INTO','ARM64_SIM_L_KERNEL_READ_ADDRESS_INTO']:
 if name=='ARM64_SIM_L_TAG_KERNEL_MEMORY':
  start=s.index('#define '+name+'(');source+=s[start:s.index('#define ARM64_SIM_L_KERNEL_LOAD_INTO',start)]
 else:source+=macro(name)
# Select the normal C/BPF address dispatcher, after its Clight form.
start=s.index('#define ARM64_SIM_L_MEM_READ_ADDRESS_INTO',s.index('#define ARM64_SIM_L_MEM_READ_ADDRESS_INTO')+1)
end=s.index('\n#endif',start);source+=s[start:end]+'\n'
body=r'''
 unsigned remaining=n&7U;read_index=n&248U;ne=choices=0;
 uint64_t cursor=base+read_index;
 for(unsigned width=4;width;width>>=1) if(remaining>=width){
  int fault;ARM64_SIM_L_READ_FAULT_INTO(fault,2,10,0,0);
  uint64_t value=0;
  if(!fault) ARM64_SIM_L_MEM_READ_ADDRESS_INTO(value,2,read_index,width,tag,KPROG_ARM64_MEM_SRC_NORMAL_LOAD);
  if(width==4)read_index|=4U;else if(width==2)read_index+=2U;
  if(width!=1)cursor+=width;
  remaining-=width;
 }
 return read_index;
}
'''
source+='static unsigned reference(unsigned n){'+body
source+='''#undef ARM64_SIM_L_KERNEL_READ_ADDRESS_INTO
#define ARM64_SIM_L_KERNEL_READ_ADDRESS_INTO(O,B,F,W,T) ARM64_SIM_L_KERNEL_LOAD_INTO((O),(const void *)(uintptr_t)cursor,0,(W),(T))
'''
source+='static unsigned candidate(unsigned n){'+body
source+=r'''
int main(void){
 uint64_t bases[]={0,1,3841,3842,4095,4096,4097,0x100000000ULL,UINT64_MAX-255,UINT64_MAX-3,UINT64_MAX};
 unsigned long cases=0,reads=0;
 for(unsigned b=0;b<sizeof(bases)/sizeof(*bases);b++)for(tag=ARM64_SIM_TAG_SCALAR;tag<=ARM64_SIM_TAG_MAP_VALUE;tag++)for(choice=0;choice<8;choice++)for(unsigned n=0;n<256;n++){
  base=bases[b];struct event expected[6];memset(events,0,sizeof events);unsigned i=reference(n),count=ne,choice_count=choices;memcpy(expected,events,sizeof events);
  memset(events,0,sizeof events);assert(candidate(n)==i);assert(count==ne);assert(choice_count==choices);assert(!memcmp(expected,events,sizeof events));cases++;reads+=ne;
 }
 printf("%lu source cases, %lu ordered reads: addresses, widths, helper selection, fault-choice counts and W10 agree\n",cases,reads);
}
'''
(S/'source-cursor.c').write_text(source)
subprocess.run(['clang-18','-O2','-Wall','-Wextra','-Wno-unused-parameter','-Wno-unused-variable',str(S/'source-cursor.c'),'-o',str(S/'source-cursor')],check=True,capture_output=True,stdin=subprocess.DEVNULL)
p=subprocess.run([str(S/'source-cursor')],check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/'source-cursor-check.json').write_text(json.dumps(dict(passed=True,stdout=p.stdout,coverage=['all tail lengths 0..255','scalar/stack/ABI/relocation/rodata/code/packet/map tags','zero and low addresses','4096 boundary','unsigned address wrap','both independent fault choices','ordered helper addresses and widths','typed dispatch retention','W10 result']),indent=2)+'\n')
print(p.stdout.strip())
