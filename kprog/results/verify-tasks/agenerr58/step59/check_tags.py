from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr58');R=Path('/workspaces/kprog-raw/agenerr58/step59');S=Path('/var/tmp/kprog-tmp/agenerr58')
lines=(W/'kprog/verifier_range_shaping.h').read_text().splitlines()
names=['ARM64_SIM_TAG_STORAGE_BYTES','ARM64_SIM_L_TAG_WORD_PTR','ARM64_SIM_L_TAG_GET_INTO','ARM64_SIM_L_TAG_SET_RAW','ARM64_SIM_L_TAG_SET']
selected=[]
for i,l in enumerate(lines):
 if any(l.startswith('#define '+n+'(') for n in names):
  selected.append(l)
  while selected[-1].endswith('\\'):
   i+=1; selected.append(lines[i])
defs='\n'.join(selected)
source='''#include <stdint.h>
#include <assert.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
typedef __u64 arm64_sim_tag_halfword __attribute__((may_alias));
#define KPROG_ARM64_STACK_TAG_SLOTS(C) ((C)/8)
#define ARM64_SIM_STACK_BYTES 288
'''+defs+'''
static __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(288)] __attribute__((aligned(8)));
static __u8 reference[36];
int main(void) {
  unsigned seed=39;
  for (unsigned step=0; step<20000; ++step) {
    seed=1664525U*seed+1013904223U; unsigned at=seed%36;
    seed=1664525U*seed+1013904223U; __u8 tag=(seed>>12)&15;
    ARM64_SIM_L_TAG_SET(at,tag); reference[at]=tag;
    for (unsigned i=0;i<36;++i) { __u8 actual;
      ARM64_SIM_L_TAG_GET_INTO(actual,i); assert(actual==reference[i]); }
  }
  return 0;
}
'''
p=S/'check_tags.c';p.write_text(source)
subprocess.run(['cc','-std=gnu11','-O2','-Wall','-Wextra','-Werror','-Wno-unknown-pragmas','-fsanitize=undefined',str(p),'-o',str(S/'check_tags')],check=True)
subprocess.run([str(S/'check_tags')],check=True)
v=dict(updates=20000,reads=720000,slots=36,tag_domain=list(range(16)),result='passed',checks=['adjacent tags preserved','eight-tag group boundaries and complete 64-bit accesses','last partial group','undefined-behavior sanitizer'])
(R/'tag-check.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
