from pathlib import Path
import subprocess,json
w=Path('/var/tmp/kprog-worktrees/kprog-arange107'); r=Path('/workspaces/kprog-raw/arange107'); s=Path('/var/tmp/kprog-tmp/arange107')
c='#include <stdint.h>\n#include <assert.h>\ntypedef uint8_t __u8;\n#define ARM64_SIM_TAG_STACK 4\n#define ARM64_SIM_TAG_ABI 1\n#define ARM64_SIM_TAG_RELOC_ADDR 7\n#define ARM64_WIDTH_64 8\n#include "/var/tmp/kprog-worktrees/kprog-arange107/kprog/formal/generated/arm64_mem_dispatch.h"\nint main(void) {for (unsigned tag=0;tag<256;tag++) {__u8 expected;KPROG_ARM64_MEM_READ_SRC_INTO(expected,0,tag,4);for(unsigned width=1;width<=4;width*=2) {__u8 actual;KPROG_ARM64_MEM_READ_SRC_INTO(actual,0,tag,width);assert(actual==expected);}}return 0;}\n'
(s/'selector.c').write_text(c)
subprocess.run(['clang-18','-O2',str(s/'selector.c'),'-o',str(s/'selector')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([str(s/'selector')],check=True,stdin=subprocess.DEVNULL)
(r/'selector-equivalence.json').write_text(json.dumps(dict(tags=256,widths=[1,2,4],cases=768,passed=True))+'\n')
print('selector equivalence: 768 cases passed')
