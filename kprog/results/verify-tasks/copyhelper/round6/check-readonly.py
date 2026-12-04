from pathlib import Path
import subprocess,sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper6/kprog')
from verifier_shaping import readonly_copy_declarations
R=Path('/workspaces/kprog-raw/copyhelper/round6');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper6')
s=(W/'kprog/formal/c/VerifierLoopShaping.h').read_text();a=s.index('#define ARM64_SIM_L_COPY_READONLY8_INTO');b=s.index('static __always_inline __u64 arm64_sim_bpf_copy_scalar8(',a)
macro=s[a:b]
pre=r'''#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_SIM_TAG_RODATA_ADDR 8
#define ARM64_SIM_TAG_MAP_VALUE 3
static const unsigned char src[]="abcdefgh";
static volatile unsigned mask,choice,tag;
static unsigned calls,reads;
#define ARM64_SIM_L_UNSPECIFIED() ((mask >> choice++)&1U)
#define ARM64_SIM_L_READ_REG_PTR(R) ((R)==0?(void*)src:(void*)dest)
#define ARM64_SIM_L_REG_TAG(R) ((R)==0?tag:ARM64_SIM_TAG_MAP_VALUE)
static int bpf_probe_read_kernel(void *d,unsigned n,const void *s) {
 assert(s==src);assert(n<=sizeof(src));memcpy(d,s,n);calls++;return 0;
}
static __u64 ref(unsigned char *dest,unsigned n) {
 unsigned i=0;unsigned char v=0;
 while(i<n) {v=ARM64_SIM_L_UNSPECIFIED()?0:src[i];dest[i++]=v;if(!v)break;}
 return ((__u64)i<<8)|v;
}
'''
post=r'''
int main(void) {
 unsigned cases=0;
 for(unsigned bound=0;bound<12;bound++)for(unsigned faults=0;faults<512;faults++) {
  unsigned char a[32],b[32];memset(a,85,sizeof(a));memset(b,85,sizeof(b));unsigned char *dest=b;
  mask=faults;choice=0;tag=ARM64_SIM_TAG_RODATA_ADDR;
  __u64 want=ref(a,bound);unsigned choices=choice;
  choice=0;calls=0;int handled=0;__u64 got=0;
  ARM64_SIM_L_COPY_READONLY8_INTO(handled,got,bound,0,1);
  if(!handled || want!=got || memcmp(a,b,sizeof(a)) || choice!=choices || calls>1) {
   printf("mismatch bound=%u mask=%u handled=%d want=%llu got=%llu choices=%u/%u calls=%u\n",bound,faults,handled,(unsigned long long)want,(unsigned long long)got,choices,choice,calls);return 1;
  }
  cases++;
 }
 printf("%u readonly-prefix cases passed: independent faults, zero/count exits, count, last byte, suffix, at most one bulk read\n",cases);
 return 0;
}
'''
(R/'readonly-check.c').write_text(pre+'\n'.join(readonly_copy_declarations([('src',b'abcdefgh\0')]))+'\n'+macro+post)
subprocess.run(['/usr/lib/llvm-18/bin/clang','-O2','-Wall','-Werror','-Wno-unused-variable',str(R/'readonly-check.c'),'-o','/var/tmp/kprog-tmp/copyhelper6/readonly-check'],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper6/readonly-check'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/'readonly-check.log').write_text(p.stdout+p.stderr);print(p.stdout,end='');p.check_returncode()
