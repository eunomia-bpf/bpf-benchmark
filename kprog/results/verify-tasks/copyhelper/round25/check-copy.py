from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper25');R=Path('/workspaces/kprog-raw/copyhelper25');S=Path('/var/tmp/kprog-tmp/copyhelper25-semantics');S.mkdir(exist_ok=True,parents=True)
p='kprog/formal/c/VerifierLoopShaping.h';old=subprocess.check_output(['git','-C',str(W),'show','8647506aeafdd710bbe76288bdb7f2e14897b361:'+p],text=True);new=(W/p).read_text()
def helper(s,name):
 s=s[s.index('static __always_inline __u64 arm64_sim_bpf_copy_scalar8('):s.index('#define ARM64_SIM_L_COPY_SCALAR8_INTO')]
 return s.replace('arm64_sim_bpf_copy_scalar8',name).replace(' __attribute__((btf_decl_tag("arg:nonnull")))','')
c=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef unsigned char __u8;
#define __always_inline inline __attribute__((always_inline))
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(I,S,E) for (int iterator_position=(S);iterator_position<(E) && (((I)=iterator_position),1);iterator_position++)
static int position, fail, readfail;
#define ARM64_SIM_L_UNSPECIFIED() (position++ == fail)
static int bpf_probe_read_kernel(void*d,unsigned n,const void*s){if(position-1==readfail){memset(d,0,n);return -1;}memcpy(d,s,n);return 0;}
'''+helper(old,'before')+helper(new,'after')+r'''
static unsigned cases;
static void check(unsigned bound,int zero,int fault,int readfault,int overlap){
 unsigned char a[16384],b[16384];memset(a,0x5a,sizeof(a));if(zero>=0)a[4096+zero]=0;memcpy(b,a,sizeof(a));
 int dest=overlap==9999?8192:4096+overlap;
 position=0;fail=fault;readfail=readfault;
 __u64 x=before((void*)(a+dest),(uintptr_t)(a+4096),bound,1);
 position=0;fail=fault;readfail=readfault;
 __u64 y=after((void*)(b+dest),(uintptr_t)(b+4096),bound,1);
 if(x!=y||memcmp(a,b,sizeof(a))){fprintf(stderr,"mismatch %u %d %d %d %d\n",bound,zero,fault,readfault,overlap);exit(1);}cases++;
}
int main(void){
 unsigned bounds[]={0,1,2,16,255,4094,4095};
 for(unsigned b=0;b<sizeof(bounds)/sizeof(*bounds);b++){
  check(bounds[b],-1,-1,-1,9999);
  for(int i=0;i<(int)bounds[b];i++){check(bounds[b],i,-1,-1,9999);check(bounds[b],-1,i,-1,9999);check(bounds[b],-1,-1,i,9999);}
  int offsets[]={-7,-1,0,1,7};for(unsigned j=0;j<5;j++)check(bounds[b],-1,-1,-1,offsets[j]);
 }
 printf("%u baseline/candidate byte-copy cases passed: bounds, zero stops, recovered faults, overlap, count and destination bytes\n",cases);
}
'''
(S/'check.c').write_text(c)
subprocess.run(['cc','-O2',str(S/'check.c'),'-o',str(S/'check')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([str(S/'check')],check=True,stdin=subprocess.DEVNULL)
