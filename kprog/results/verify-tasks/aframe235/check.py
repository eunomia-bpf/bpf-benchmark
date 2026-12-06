from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-aframe235');R=Path('/workspaces/kprog-raw/aframe235');D=Path('/var/tmp/kprog-tmp/aframe235');D.mkdir(parents=True,exist_ok=True)
s=(W/'kprog/formal/c/VerifierLoopShaping.h').read_text();a=s.index('static __attribute__((noinline)) __u64 arm64_sim_bpf_copy_scalar8(');b=s.index('\n#define ARM64_SIM_L_COPY_SCALAR8_INTO',a);new=s[a:b].replace('arm64_sim_bpf_copy_scalar8','changed').replace(' __attribute__((btf_decl_tag("arg:nonnull")))','');old=new.replace('changed(', 'retained(').replace('    __u64 result = 0;\n','').replace('            result = ((__u64)count << 8) | byte;\n            break;', '            return ((__u64)count << 8) | byte;').replace('    return result;', '    return 0;')
prefix=r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
#define bpf_for(i,a,b) for(i=(a);i<(b);++i)
static unsigned sequence, fixture, reads;
static int unspecified(void) { return fixture==3 && sequence++==17; }
#define ARM64_SIM_L_UNSPECIFIED() unspecified()
static int bpf_probe_read_kernel(void *p,unsigned size,const void *source) {
 uintptr_t address=(uintptr_t)source; unsigned i=(unsigned)(address&4095);++reads;
 __u8 value=(fixture==1 && i==13)||(fixture==2&&i==2047)?0:(__u8)(1+i%255);
 memcpy(p,&value,size);return 0;
}
'''
main=r'''
int main(void) {
 struct arm64_sim_bpf_byte_span a,b; unsigned long cases=0;
 for(unsigned limit=0;limit<=4095;limit++) for(fixture=0;fixture<4;fixture++)
 for(unsigned scalar=0;scalar<2;scalar++) for(unsigned full=0;full<2;full++) {
  __u64 base=fixture==0?0:0x100000;memset(&a,0xa5,sizeof(a));memset(&b,0xa5,sizeof(b));
  sequence=reads=0;__u64 x=retained(&a,base,limit,scalar,full);unsigned n=reads,q=sequence;
  sequence=reads=0;__u64 y=changed(&b,base,limit,scalar,full);
  if(x!=y || n!=reads || q!=sequence || memcmp(&a,&b,sizeof(a)))abort();cases++;
 }
 printf("PASS %lu bound, scalar-address, fault-choice and exit-mode differential cases\n",cases);
}
'''
(D/'check.c').write_text(prefix+old+new+main)
subprocess.run(['cc','-O2','-Werror',str(D/'check.c'),'-o',str(D/'check')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([str(D/'check')],check=True,stdin=subprocess.DEVNULL)
