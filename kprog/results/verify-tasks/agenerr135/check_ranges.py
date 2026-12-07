from pathlib import Path
import json,subprocess,tempfile
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr135')
h=(W/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
a=h.index('#define ARM64_SIM_L_MEMORY_TAG_TRANSFER('); b=h.index('\n#define ',a+10)
macro=h[a:b].replace('_Pragma("unroll")','')
pre=r"""#include <stdint.h>
#include <string.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint8_t __u8;
#define ARM64_SIM_STACK_BYTES 256U
#define ARM64_SIM_TAG_STACK 1
#define ARM64_SIM_TAG_RETURN 2
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_STACK_SAVED_SCALAR32 3
#define ARM64_SIM_L_STACK_INDEX(D) (D)
#define ARM64_SIM_L_STACK_SP() 0
#define ARM64_SIM_L_TAG_SET(I,T) (tags[(I)]=(T))
#define ARM64_SIM_L_TAG_GET_INTO(T,I) ((T)=tags[(I)])
#define ARM64_SIM_L_STACK_PAYLOAD_STORE(I,T) ((void)0)
#define ARM64_SIM_L_STACK_PAYLOAD_LOAD(I) 0
#define ARM64_SIM_L_STACK_POINTER_TAG(T) 0
#define ARM64_SIM_L_STACK_POINTER_READ_INTO(T,I) ((T)=0)
#define ARM64_SIM_L_STACK_POINTER_SAVE(I,T) ((void)0)
#define ARM64_SIM_L_SCALAR_STACK_ALIAS_WRITE() ((void)0)
"""
body=''
calls=[]
for n in range(2048):
 dst=n%257;length=(n*37//257)%(257-dst)
 body+='static __attribute__((noinline)) int test%d(void){__u8 tags[32],expected[32];\n'%n
 calls.append('if(test%d())return 1;'%n)
 body+='for(unsigned k=0;k<32;k++)tags[k]=expected[k]=(k*7+%d)%%13;\n'%n
 body+='for(unsigned k=%d;k<%d;k++)expected[k/8]=0;\n'%(dst,dst+length)
 body+='ARM64_SIM_L_MEMORY_TAG_TRANSFER(%dU,ARM64_SIM_TAG_STACK,0,0,%dU,0);\n'%(dst,length)
 body+='return memcmp(tags,expected,32)!=0;}\n'
body+='int main(void){'+''.join(calls)+'return 0;}\n'
with tempfile.TemporaryDirectory(prefix='fixed-tag-range-') as d:
 p=Path(d);(p/'check.c').write_text(pre+macro+body)
 subprocess.run(['clang-18','-O1','-Werror',str(p/'check.c'),'-o',str(p/'check')],stdin=subprocess.DEVNULL,check=True)
 subprocess.run([str(p/'check')],stdin=subprocess.DEVNULL,check=True)
print(json.dumps(dict(status='passed',constant_ranges=2048,capacity=256,checks='logical tags match byte-write reference; zero and unaligned ranges preserve untouched tags')))
