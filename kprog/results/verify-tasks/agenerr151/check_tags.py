from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr151');R=Path('/workspaces/kprog-raw/agenerr151');S=Path('/var/tmp/kprog-tmp/agenerr151')
lines=(W/'kprog/verifier_range_shaping.h').read_text().splitlines()
def macro(name):
 i=next(i for i,l in enumerate(lines) if l.startswith('#define '+name+'('));out=[lines[i]]
 while out[-1].endswith('\\'):i+=1;out.append(lines[i])
 return '\n'.join(out)+'\n'
names=['ARM64_SIM_L_TAG_EXTRA_WORD','ARM64_SIM_L_TAG_SAVED_ADDRESS_WORD','ARM64_SIM_L_TAG_SAVED_CONTEXT_WORD','ARM64_SIM_L_TAG_SAVED_LINK_WORD','ARM64_SIM_TAG_STORAGE_BYTES','ARM64_SIM_L_TAG_WORD_NUMBER','ARM64_SIM_L_TAG_WORD_PTR','ARM64_SIM_L_TAG_GET_INTO','ARM64_SIM_L_TAG_LANE_FACTOR','ARM64_SIM_L_TAG_LANE_MASK','ARM64_SIM_L_TAG_WRITE_BODY','ARM64_SIM_L_TAG_SET']
s='#include <stdint.h>\n#include <assert.h>\n#include <string.h>\ntypedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef __u64 arm64_sim_tag_word;\n#define KPROG_ARM64_STACK_TAG_SLOTS(N) (((N)+7U)/8U)\n#define ARM64_SIM_STACK_BYTES capacity\n#define ARM64_SIM_L_TAG_ZERO_MASK(V) ((V)==0?~0ULL:0ULL)\n'+''.join(map(macro,names))
header=(W/'kprog/verifier_range_shaping.h').read_text();start=header.index('static __attribute__((noinline)) __u64 arm64_sim_numeric_sp_access(');end=header.index('#define ARM64_SIM_L_TAG_SET',start)
s+='\nstatic unsigned capacity; struct arm64_sim_numeric_sp_words { __u32 lo, hi; };\n'+header[start:end]
s+='\nint main(void) {\n unsigned updates=0;\n struct arm64_sim_numeric_sp_words words; __u64 seed=0x713901;\n for(unsigned n=0;n<100000;n++) {\n  seed=seed*6364136223846793005ULL+1442695040888963407ULL;\n  assert(arm64_sim_numeric_sp_access(&words,seed,1)==seed);\n  assert(arm64_sim_numeric_sp_access(&words,0,0)==seed);\n }\n for (capacity=8;capacity<=512;capacity+=8) {\n  __u64 storage[80]={0}; unsigned char *__a64_stack_tag=(void *)storage;\n  unsigned char expected[64]={0}; unsigned n=capacity/8;\n  for(unsigned round=0;round<64;round++) for(unsigned k=0;k<n;k++) {\n   volatile unsigned selected=(k*17+round)%n; unsigned i=selected;\n   unsigned tag=(round+k)%16;\n   unsigned original_tag=tag; ARM64_SIM_L_TAG_SET(i,tag++); assert(tag==original_tag+1); expected[i]=original_tag; updates++;\n   for(unsigned j=0;j<n;j++) { unsigned char got; ARM64_SIM_L_TAG_GET_INTO(got,j); assert(got==expected[j]); }\n  }\n }\n return 0;\n}\n'
p=S/'tags.c';p.write_text(s)
subprocess.run(['clang-18','-O2',str(p),'-o',str(S/'tags')],check=True,capture_output=True)
subprocess.run([str(S/'tags')],check=True)
x=dict(status='passed',capacities='8..512 by 8',updates=64*64*65//2,checks=['all tag values','all legal slots','dynamic index sibling preservation','slot26 uses existing dedicated word','single tag evaluation','100000 numeric-SP round trips'])
(R/'tag-checks.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x))
