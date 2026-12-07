"""Check combined dead-tag masks against independent logical tags."""
import ast, collections, json, subprocess, tempfile
from pathlib import Path
ROOT=Path('/var/tmp/kprog-worktrees/kprog-agenerr135')
source=(ROOT/'kprog/arm64/micro-prog/generate_micro_sim_proofs.py').read_text()
function=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='dead_stack_tag_resets')
ns={'OrderedDict':collections.OrderedDict};exec(compile(ast.Module(body=[function],type_ignores=[]),'<reset>','exec'),ns)
reset=ns['dead_stack_tag_resets']
text=(ROOT/'kprog/verifier_range_shaping.h').read_text();macros=text[text.index('#define ARM64_SIM_L_TAG_EXTRA_WORD'):text.index('/* Architectural bytes')]
macros=macros.replace('asm volatile("%0 >>= 63\\n\\t%0 += -1" : "+r"(__to));','__to=(__to>>63)-1ULL;').replace('asm volatile("" : "+r"(__lf));','')
macros=macros.replace('arm64_sim_l_tag_set(__u8 *__a64_stack_tag, __u64 index, __u8 tag)','arm64_sim_l_tag_set(__u8 *__a64_stack_tag, __u64 index, __u8 tag, unsigned capacity)').replace('arm64_sim_l_tag_set(__a64_stack_tag, (INDEX), (TAG))','arm64_sim_l_tag_set(__a64_stack_tag, (INDEX), (TAG), capacity)')
# Host capacities are runtime values; BPF unrolling does not affect tag semantics.
macros=macros.replace('_Pragma("unroll")', '')
prelude='#include <stdint.h>\n#include <string.h>\n#undef __always_inline\n#define __always_inline inline __attribute__((always_inline))\ntypedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8; typedef __u64 arm64_sim_tag_word __attribute__((may_alias));\n#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((__u32)(C)+7U)/8U)\n#define ARM64_SIM_STACK_BYTES capacity\n'
body='int main(void) { for(unsigned capacity=1;capacity<=512;capacity++) { unsigned count=(capacity+7)/8; for(unsigned trial=0;trial<16;trial++) { __u64 storage[80]={0}; __u8 reference[64];\n#define __a64_stack_tag ((__u8 *)storage)\nfor(unsigned k=0;k<count;k++){reference[k]=(k*7+trial)%13;ARM64_SIM_L_TAG_SET(k,reference[k]);}\nswitch(count*16+trial) {\n'
cases=0
for count in range(1,65):
 for trial in range(16):
  slots=[k for k in range(count) if ((k*13+trial*7)%17)<trial and (trial%2==0 or k not in {3,4,5,22,26})]
  body+='case %d: %s %s break;\n'%(count*16+trial,' '.join(reset(slots, count)),' '.join('reference[%d]=0;'%k for k in slots));cases+=1
body+='} for(unsigned k=0;k<count;k++){__u8 actual;ARM64_SIM_L_TAG_GET_INTO(actual,k);if(actual!=reference[k])return 1;} } } return 0; }\n'
with tempfile.TemporaryDirectory(prefix='tag-mask-') as d:
 p=Path(d);(p/'check.c').write_text(prelude+macros+body)
 subprocess.run(['clang-18','-O1','-Werror',str(p/'check.c'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print(json.dumps(dict(capacities=512,reset_cases=cases,executions=512*16,live_slots=[3,4,5,22,26],status='passed')))
