from pathlib import Path
import subprocess,json
root=Path('/var/tmp/kprog-worktrees/kprog-arange123'); raw=Path('/workspaces/kprog-raw/arange123');scratch=Path('/var/tmp/kprog-tmp/arange123');scratch.mkdir(parents=True,exist_ok=True)
s=(root/'kprog/verifier_range_shaping.h').read_text()
names=['ARM64_SIM_TAG_STORAGE_BYTES','ARM64_SIM_L_TAG_WORD_PTR','ARM64_SIM_L_TAG_GET_INTO','ARM64_SIM_L_TAG_SET']
macros='\n'.join(next(l for l in s.splitlines() if l.startswith('#define '+n+'(')) for n in names)
a=s.index('#define ARM64_SIM_L_SCALAR_STACK_INVALIDATE()');b=s.index('\n#else',a);macros+='\n'+s[a:b]
code='''#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;typedef uint64_t arm64_sim_tag_word __attribute__((may_alias));
#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((C)+7U)/8U)
#define ARM64_SIM_STACK_BYTES cap
#define ARM64_SIM_STACK_SAVED_SCALAR 11U
#define ARM64_SIM_STACK_SAVED_SCALAR32 12U
'''+macros+'''
int main(void) {
 uint64_t checks=0; uint32_t rng=123;
 for(unsigned cap=8;cap<=4096;cap+=8) {
  __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(4096)] __attribute__((aligned(8)))={0};
  __u8 expected[512]={0};unsigned count=KPROG_ARM64_STACK_TAG_SLOTS(cap);
  unsigned bytes=ARM64_SIM_TAG_STORAGE_BYTES(cap);memset(__a64_stack_tag,165,sizeof __a64_stack_tag);memset(__a64_stack_tag,0,bytes);
  for(unsigned step=0;step<2048;step++) {
   rng=rng*1664525U+1013904223U;unsigned index=(rng>>8)%count;unsigned tag=(rng>>24)&15;
   assert((__u8*)ARM64_SIM_L_TAG_WORD_PTR(index)+8<=__a64_stack_tag+bytes);
   ARM64_SIM_L_TAG_SET(index,tag);expected[index]=tag;
   if(step%31==0) { ARM64_SIM_L_SCALAR_STACK_INVALIDATE();for(unsigned j=0;j<count;j++) if(expected[j]==11||expected[j]==12)expected[j]=0; }
   for(unsigned j=0;j<count;j++){__u8 got;ARM64_SIM_L_TAG_GET_INTO(got,j);assert(got==expected[j]);checks++;}
  }
  for(unsigned j=bytes;j<sizeof __a64_stack_tag;j++)assert(__a64_stack_tag[j]==165);
 }
 printf("%llu tag read/write/invalidation comparisons passed\\n",(unsigned long long)checks);
}
'''
(scratch/'tags.c').write_text(code)
subprocess.run(['clang-18','-O2','-Wall','-Werror','-Wno-pass-failed',str(scratch/'tags.c'),'-o',str(scratch/'tags')],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run([str(scratch/'tags')],check=True,text=True,capture_output=True,stdin=subprocess.DEVNULL)
(raw/'tag-check.json').write_text(json.dumps(dict(result=p.stdout.strip(),source=str(root/'kprog/verifier_range_shaping.h'),capacities_bytes=[8,4096],updates_per_capacity=2048),indent=2)+'\n');print(p.stdout.strip())
