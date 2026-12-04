from pathlib import Path
import subprocess,json,sys
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper');R=Path('/workspaces/kprog-raw/copyhelper/round5')
phase=sys.argv[1] if len(sys.argv)>1 else 'candidate'
if phase=='candidate':
 subprocess.run(['/usr/lib/llvm-18/bin/clang','-O2','-Wall','-Werror',str(R/'candidate-copy-check.c'),'-o','/var/tmp/kprog-tmp/copyhelper5-check'],check=True,stdin=subprocess.DEVNULL)
 p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper5-check'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 print(p.stdout,end='');sys.exit(p.returncode)
s=subprocess.check_output(['git','-C','/workspaces/repository','show','252f7ed9822c22cf9d1bf84ffff1127d948164e3:kprog/formal/c/VerifierLoopShaping.h'],text=True)

a=s.index('static __always_inline __u64 arm64_sim_bpf_copy_scalar8(');b=s.index('\n#define ARM64_SIM_L_COPY_SCALAR8_INTO',a)
arm=s[a:b].replace(' __attribute__((btf_decl_tag("arg:nonnull")))','')
a=s.index('static __attribute__((always_inline)) inline __u64 x86_sim_bpf_copy_bytes(');b=s.index('\n#define X86_SIM_L_COPY_SCALAR8_INTO',a);x86=s[a:b]
pre=r'''#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
#undef __always_inline
#define __always_inline __attribute__((always_inline)) inline
#define bpf_for(i,a,b) for(i=(a);i<(int)(b);++i)
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
struct x86_sim_bpf_byte_span { __u8 byte[4095]; };
static unsigned long origin; static int fault_start,forced_failure,choice_at,choice_pos;
#define ARM64_SIM_L_UNSPECIFIED() (choice_pos++==choice_at)
static int bpf_probe_read_kernel(void *d,unsigned n,const void *s) {
 unsigned long off=(unsigned long)s-origin;
 if((fault_start>=0 && off+n>(unsigned)fault_start) || (forced_failure && n>1)) {memset(d,0,n);return -1;}
 memcpy(d,s,n);return 0;
}
static __u64 reference(unsigned char *d,unsigned char *s,unsigned n,int arm) {
 unsigned i=0;unsigned char v=0;
 for(;i<n;) {if(arm && (int)i==choice_at)v=0;else bpf_probe_read_kernel(&v,1,s+i);d[i++]=v;if(!v)break;}
 return ((__u64)i<<8)|v;
}
'''
post=r'''
int main(void) {
 unsigned cases=0,failures=0,kind_cases[2]={0},kind_failures[2]={0};unsigned char a[12288],b[12288];
 unsigned lengths[]={0,1,2,15,16,17,31,32,33,63,64,127,128,255,256,4094,4095};
 for(unsigned arm=0;arm<2;arm++)for(unsigned kind=0;kind<2;kind++)for(unsigned force=0;force<2;force++)
 for(unsigned li=0;li<sizeof(lengths)/sizeof(*lengths);li++)
 for(unsigned off=0;off<17;off++)for(int fault=-1;fault<34;fault++)
 for(int zero=-1;zero<34;zero++)for(int choice=-1;choice<2;choice++) {
  unsigned n=lengths[li],src=4096+off,dst=kind?src+1:0;
  memset(a,65,sizeof(a));if(zero>=0)a[src+zero]=0;memcpy(b,a,sizeof(a));
  fault_start=fault;forced_failure=force;choice_at=choice;choice_pos=0;origin=(unsigned long)(a+src);
  __u64 want=reference(a+dst,a+src,n,arm);
  choice_pos=0;origin=(unsigned long)(b+src);
  __u64 got=arm?arm64_sim_bpf_copy_scalar8((void*)(b+dst),(__u64)(b+src),n):x86_sim_bpf_copy_bytes((void*)(b+dst),(__u64)(b+src),n);
  if(want!=got || memcmp(a,b,sizeof(a))) {
   if(failures<8)printf("mismatch arm=%u overlap=%u length=%u source_offset=%u fault=%d zero=%d choice=%d native_count=%llu candidate_count=%llu\n",arm,kind,n,off,fault,zero,choice,(unsigned long long)(want>>8),(unsigned long long)(got>>8));
   failures++;kind_failures[kind]++;
  }
  cases++;kind_cases[kind]++;
 }
 printf("cases=%u failures=%u nonoverlap_cases=%u nonoverlap_failures=%u overlap_cases=%u overlap_failures=%u\n",cases,failures,kind_cases[0],kind_failures[0],kind_cases[1],kind_failures[1]);
 return failures?1:0;
}
'''
(R/(phase+'-copy-check.c')).write_text(pre+arm+'\n'+x86+post)
# The candidate and baseline execute the same cases. Compile the actual bodies.
subprocess.run(['/usr/lib/llvm-18/bin/clang','-O2','-Wall','-Werror',str(R/(phase+'-copy-check.c')),'-o','/var/tmp/kprog-tmp/copyhelper5-check'],check=True,stdin=subprocess.DEVNULL)
p=subprocess.run(['/var/tmp/kprog-tmp/copyhelper5-check'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
(R/(phase+'-copy-check.log')).write_text(p.stdout);print(p.stdout,end='')
