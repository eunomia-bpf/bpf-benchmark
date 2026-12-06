import ctypes,json,subprocess,random
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-arange101');R=Path('/workspaces/kprog-raw/arange101');S=Path('/var/tmp/kprog-tmp/arange101');S.mkdir(parents=True,exist_ok=True)
s=subprocess.check_output(['git','-C','/workspaces/repository','show','84721d3666:kprog/arm64/arm64_sim_local_bpf.h'],text=True);a=s.index('#define ARM64_SIM_L_STACK_RELEASE(OLD)');b=s.index('\n\n',a);macro=s[a:b]
assert '__a64_release_j<32U' in macro
head="""#include <stdint.h>
typedef int64_t __s64;typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define ARM64_SIM_STACK_BYTES 496
#define ARM64_SIM_STACK_BIAS 248
#define KPROG_ARM64_STACK_WORDS(N) (((N)+7)/8)
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_L_STACK_SP() new_sp
#define ARM64_SIM_L_UNSPECIFIED() (++reads)
#define ARM64_SIM_L_TAG_SET(W,T) (tags[(W)]=(T))
"""
body="""
uint32_t release(int64_t old_sp,int64_t new_sp,uint8_t *bytes,uint8_t *outtags) {
struct {uint8_t b[496];} __a64_stack;
uint8_t tags[62];uint32_t reads=0;
for(int i=0;i<496;i++) __a64_stack.b[i]=(uint8_t)(i^0xa5);
for(int i=0;i<62;i++) tags[i]=13;
ARM64_SIM_L_STACK_RELEASE(old_sp);
for(int i=0;i<496;i++) bytes[i]=__a64_stack.b[i];
for(int i=0;i<62;i++) outtags[i]=tags[i];
return reads;
}
"""
(S/'release.c').write_text(head+macro+'\n'+body)
subprocess.run(['clang-18','-O2','-fsanitize=undefined','-fsanitize-trap=undefined','-shared','-fPIC',str(S/'release.c'),'-o',str(S/'release.so')],check=True,stdin=subprocess.DEVNULL)
fn=ctypes.CDLL(str(S/'release.so')).release;fn.argtypes=[ctypes.c_int64,ctypes.c_int64,ctypes.POINTER(ctypes.c_uint8),ctypes.POINTER(ctypes.c_uint8)];fn.restype=ctypes.c_uint32
U=ctypes.c_uint8*496;T=ctypes.c_uint8*62
bounds=sorted(set([-2**63,2**63-1,-1000,1000]+list(range(-280,281))))
rng=random.Random(101);cases=[(a,b) for a in bounds for b in bounds]+[(rng.randint(-100000,100000),rng.randint(-100000,100000)) for _ in range(10000)]
for old,new in cases:
 u=U();t=T();n=fn(old,new,u,t)
 start=max(old,-248);end=min(new,248);count=max(0,end-start) if new>old else 0
 expected=[i^0xa5 for i in range(496)];expected=[v&255 for v in expected]
 for i in range(count):expected[start+248+i]=(i+1)&255
 tags=[0 if new>old and w*8-248<new and w*8+8-248>old else 13 for w in range(62)]
 assert n==count and list(u)==expected and list(t)==tags,(old,new,n,count)
result=dict(cases=len(cases),arena_bytes=496,block_bytes=32,byte_values=True,independent_read_count_and_order=True,all_tags=True,signed_extremes=True,undefined_behavior_instrumentation=True)
(R/'release-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
