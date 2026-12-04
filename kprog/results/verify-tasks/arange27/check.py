from pathlib import Path
import subprocess
s=Path('/var/tmp/kprog-worktrees/kprog-arange27/kprog/formal/c/VerifierLoopShaping.h').read_text();helper=s[s.index('static __always_inline __u64 arm64_sim_bpf_copy_scalar8'):s.index('#define ARM64_SIM_L_COPY_SCALAR8_INTO')]
c='''#include <stdint.h>
#include <string.h>
#include <stdio.h>
#define __u8 uint8_t
#define __u32 uint32_t
#define __u64 uint64_t
#define __always_inline inline __attribute__((always_inline))
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(i,a,b) for((i)=(a);(i)<(b);++(i))
static unsigned pos,fault;
#define ARM64_SIM_L_UNSPECIFIED() (pos++==fault)
#define bpf_probe_read_kernel(dst,size,src) memcpy(dst,src,size)
'''+helper+'''
int main(void){
 static unsigned char src[4095],actual[4100],expected[4100]; unsigned cases=0;
 for(unsigned bound=0;bound<=4095;bound++) for(unsigned full=0;full<2;full++) for(unsigned mode=0;mode<12;mode++){
  memset(src,123,sizeof(src)); unsigned z=mode%3==0?0:mode%3==1?bound/2:4095;
  if(z<4095)src[z]=0;
  fault=mode/3==0?5000:mode/3==1?0:mode/3==2?bound/2:bound;pos=0;
  memset(actual,77,sizeof(actual));memset(expected,77,sizeof(expected));
  __u64 got=arm64_sim_bpf_copy_scalar8((void*)actual,(uintptr_t)src,bound,0,full);
  unsigned count=0;unsigned char value=0;
  while(count<bound){value=count==fault?0:src[count];expected[count++]=value;if(!value)break;}
  __u64 want=value && !full ? value : ((__u64)count<<8)|value;
  if(got!=want||memcmp(actual,expected,sizeof(actual))||pos!=count)return 1;cases++;
 }
 puts("98304 copy differential cases passed: bound, bytes, extent, result and read-choice count");return 0;
}
'''
r=Path('/workspaces/kprog-raw/arange27');(r/'copy4.c').write_text(c)
subprocess.run(['clang-18','-O2','-Wno-macro-redefined',str(r/'copy4.c'),'-o','/var/tmp/kprog-tmp/arange27/copy4'],check=True,stdin=subprocess.DEVNULL)
subprocess.run(['/var/tmp/kprog-tmp/arange27/copy4'],check=True,stdin=subprocess.DEVNULL)
