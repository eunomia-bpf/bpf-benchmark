from pathlib import Path
import subprocess
R=Path('/workspaces/kprog-raw/copyhelper/round5');W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper')
pre=(R/'baseline-copy-check.c').read_text().split('static __always_inline __u64 arm64_sim_bpf_copy_scalar8(')[0]
s=(W/'kprog/formal/c/VerifierLoopShaping.h').read_text();s=s[s.index('static __always_inline __u64 arm64_sim_bpf_copy_scalar8('):s.index('\n#else\n#define ARM64_SIM_L_COPY_SCALAR8_INTO')].replace(' __attribute__((btf_decl_tag("arg:nonnull")))','')
pre+='''
#define ARM64_SIM_TAG_MAP_VALUE 3
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_L_REG_TAG_INTO(V,R) ((V)=tags[R])
#define ARM64_SIM_L_READ_REG(R) (bound)
#define ARM64_SIM_L_READ_REG_PTR_INTO(V,R) ((V)=dest)
#define ARM64_SIM_L_READ_REG_RAW_INTO(V,R) ((V)=(unsigned long)source)
static volatile unsigned bound,tags[2];
'''
post=r'''
static __attribute__((noinline)) int invoke(unsigned char *dest,unsigned char *source,__u64 *out) {
 int handled;ARM64_SIM_L_COPY_SCALAR8_INTO(handled,*out,0,0,1);return handled;
}
int main(void) {
 unsigned cases=0,lengths[]={0,1,2,15,16,4094,4095,4096};
 for(unsigned i=0;i<8;i++)for(unsigned st=0;st<2;st++)for(unsigned dt=0;dt<2;dt++) {
  unsigned char a[4100],b[4100],source[4100];memset(a,85,sizeof(a));memset(b,85,sizeof(b));memset(source,65,sizeof(source));source[1]=0;
  bound=lengths[i];tags[0]=st?2:0;tags[1]=dt?2:3;
  __u64 got=0,want=0;fault_start=-1;forced_failure=0;choice_at=-1;choice_pos=0;origin=(unsigned long)source;
  int handled=invoke(b,source,&got);int expected=bound<=4095 && !st && !dt;
  if(handled!=expected)return 1;
  if(expected)want=reference(a,source,bound,1);
  if(memcmp(a,b,sizeof(a)) || got!=want)return 2;
  cases++;
 }
 printf("%u runtime copy-contract cases passed: dynamic native bounds and tags, zero length, out-of-range fallback, bytes and result\n",cases);return 0;
}
'''
(R/'contract-check.c').write_text(pre+s+post)
subprocess.run(['/usr/lib/llvm-18/bin/clang','-O2','-Wall','-Werror',str(R/'contract-check.c'),'-o','/var/tmp/kprog-tmp/copyhelper5-contract'],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper5-contract'],check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL);(R/'contract-check.log').write_text(p.stdout);print(p.stdout,end='')
