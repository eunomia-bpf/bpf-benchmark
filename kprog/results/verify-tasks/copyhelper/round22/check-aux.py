from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper22');R=Path('/workspaces/kprog-raw/copyhelper22');S=Path('/var/tmp/kprog-tmp/copyhelper22-check');S.mkdir(exist_ok=True)
h=(W/'kprog/verifier_range_shaping.h').read_text();a=h.index('#define ARM64_SIM_L_STACK_POINTER_NAME_');b=h.index('\n#else\n#define ARM64_SIM_L_DECLARE_STACK_POINTERS() \\\n    __u64 __a64_stack_pointers',a)
c='''#include <stdint.h>
#include <assert.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_SIM_STACK_POINTER_WORDS(M) M(0) M(1)
#define ARM64_SIM_STACK_POINTER_TYPE(I) __typeof__(__builtin_choose_expr((I)==0,(__u32)0,(__u64)0))
#define ARM64_SIM_STACK_POINTER_BINDINGS(M) M(0,0) M(1,1)
'''+h[a:b]+'''
int main(void) {
 ARM64_SIM_L_DECLARE_STACK_POINTERS();
 struct { __u64 q[2]; } __a64_stack = {{0xaaaaaaaa55555555ULL,0xbbbbbbbb66666666ULL}};
 assert(__a64_stack_pointer_0==0 && __a64_stack_pointer_1==0);
 for (__u64 i=0;i<65536;i++) {
  __u64 x=(i<<48)|(i<<16)|i, y;
  ARM64_SIM_L_STACK_POINTER_SAVE(0,x);
  ARM64_SIM_L_STACK_POINTER_SAVE(1,x);
  ARM64_SIM_L_STACK_POINTER_READ_INTO(y,0);assert(y==(__u32)x);
  ARM64_SIM_L_STACK_POINTER_READ_INTO(y,1);assert(y==x);
  /* Untagged observations use architectural bytes, independently of cells. */
  assert(__a64_stack.q[0]==0xaaaaaaaa55555555ULL);
  assert(__a64_stack.q[1]==0xbbbbbbbb66666666ULL);
 }
 puts("65536 narrow/wide auxiliary store-read cases and architectural-byte independence passed");
}
'''
(S/'check.c').write_text(c)
subprocess.run(['cc','-O2','-Wall','-Werror',str(S/'check.c'),'-o',str(S/'check')],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run([str(S/'check')],check=True,text=True,capture_output=True,stdin=subprocess.DEVNULL);(R/'aux-semantics.log').write_text(p.stdout);print(p.stdout.strip())
