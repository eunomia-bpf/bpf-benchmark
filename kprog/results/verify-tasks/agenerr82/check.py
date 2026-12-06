from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-agenerr82');R=Path('/workspaces/kprog-raw/agenerr82');S=Path('/var/tmp/kprog-tmp/agenerr82/check');S.mkdir(parents=True,exist_ok=True)
def helper(text,name):
 a=text.index('static __always_inline __u64 arm64_sim_bpf_copy_scalar8(');b=text.index('\n}',a)+2
 return text[a:b].replace('arm64_sim_bpf_copy_scalar8(',name+'(')
old=subprocess.run(['git','show','c5da14efe2:kprog/formal/c/VerifierLoopShaping.h'],cwd=W,capture_output=True,text=True,check=True,stdin=subprocess.DEVNULL).stdout
new=(W/'kprog/formal/c/VerifierLoopShaping.h').read_text()
code=r"""
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint8_t __u8;
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
static int unspecified, reads;
#define ARM64_SIM_L_UNSPECIFIED() unspecified
#define bpf_for(var,start,end) for ((var)=(start); (var)<(end); ++(var))
static int bpf_probe_read_kernel(void *dst, size_t n, const void *src) { ++reads; memcpy(dst,src,n); return 0; }
"""+helper(old,'before')+'\n'+helper(new,'after')+r"""
int main(void) {
 unsigned char data[4095]; struct arm64_sim_bpf_byte_span a,b; unsigned long cases=0;
 for (unsigned limit=0;limit<4096;++limit) for(int zero_case=0;zero_case<4;++zero_case)
 for(int full=0;full<2;++full) for(int fault=0;fault<2;++fault) {
  memset(data,73,sizeof data); if(limit && zero_case) data[zero_case==1?0:zero_case==2?limit/2:limit-1]=0;
  memset(&a,165,sizeof a); memset(&b,165,sizeof b); unspecified=fault;
  uint64_t bound=limit | (1ULL<<42) | 0x90000000ULL;
  reads=0; uint64_t x=before(&a,(uintptr_t)data,bound,0,full); int first_reads=reads;
  reads=0; uint64_t y=after(&b,(uintptr_t)data,bound,0,full);
  if(x!=y || first_reads!=reads || memcmp(&a,&b,sizeof a)) return 1;
  ++cases;
 }
 for(unsigned limit=0;limit<4096;++limit) {
  memset(&a,165,sizeof a);memset(&b,165,sizeof b);unspecified=0;
  reads=0;uint64_t x=before(&a,0,limit,1,0);int first_reads=reads;
  reads=0;uint64_t y=after(&b,0,limit,1,0);
  if(x!=y || first_reads!=reads || memcmp(&a,&b,sizeof a))return 2;
  ++cases;
 }
 printf("{\"status\":\"passed\",\"cases\":%lu,\"checks\":[\"returned count and byte\",\"all destination bytes\",\"read-call count\",\"zero exit\",\"masked bound\",\"scalar low-address path\"]}\n",cases);
}
"""
(S/'check.c').write_text(code)
p=subprocess.run(['clang-18','-O2','-Wno-unknown-attributes',str(S/'check.c'),'-o',str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL)
if p.returncode:raise RuntimeError(p.stderr)
p=subprocess.run([str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
result=json.loads(p.stdout);(R/'check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
