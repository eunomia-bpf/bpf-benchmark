from pathlib import Path
import subprocess, json
W=Path(__file__).resolve().parents[4];R=Path('/workspaces/kprog-raw/agenerr92');S=Path('/var/tmp/kprog-tmp/agenerr92/check');S.mkdir(parents=True,exist_ok=True)
def function(s):
 a=s.index('static __always_inline __u64\narm64_sim_bpf_probe_load_into(');return s[a:s.index('\n}',a)+2]
p='kprog/arm64/arm64_sim_local_bpf.h'
old=function(subprocess.check_output(['git','show','2d172060ec:'+p],cwd=W,text=True,stdin=subprocess.DEVNULL))
new=function((W/p).read_text());assert new!=old
prefix='''#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64; typedef int64_t __s64; typedef uint32_t __u32; typedef uint8_t __u8;
#define __always_inline inline
#define bpf_for(v,a,b) for((v)=(a);(v)<(b);++(v))
#define ARM64_SIM_L_UNSPECIFIED() 0
struct arm64_sim_bpf_byte_span { __u8 byte[4095]; };
static __u64 arm64_sim_bpf_probe_read_into(__u64 *v,const void *b,__s64 o,__u8 w){return 0;}
static void bpf_probe_read_kernel(void *d,unsigned n,const void *s){memcpy(d,s,n);}
'''
main=r'''int main(void) { unsigned long cases=0;
for(unsigned n=0;n<4096;n++) for(unsigned v=0;v<4;v++) for(unsigned align=0;align<8;align++) {
 unsigned char a[4120],b[4120]; memset(a,165,sizeof a);memset(b,165,sizeof b); __u64 x=99,y=99;
 __s64 len=(__s64)(0x123450000000ULL|n); __u64 byte=(__u64[]){0,1,255,0x123456789abcULL}[v];
 __u64 ra=before(&x,byte,len,4,(void*)(a+8+align)),rb=after(&y,byte,len,4,(void*)(b+8+align));
 if(x!=y||ra!=rb||memcmp(a,b,sizeof a))return 1;
 for(unsigned i=0;i<sizeof b;i++)if(b[i]!=(i>=8+align&&i<8+align+n?(__u8)byte:165))return 2;
 ++cases; }
 printf("{\"status\":\"passed\",\"cases\":%lu,\"checks\":[\"all masked lengths\",\"all eight alignments\",\"exact byte prefix\",\"prefix and suffix guards\",\"return and output value\"]}\n",cases); }
'''
(S/'check.c').write_text(prefix+old.replace('arm64_sim_bpf_probe_load_into(','before(')+'\n'+new.replace('arm64_sim_bpf_probe_load_into(','after(')+'\n'+main)
p=subprocess.run(['gcc','-O2','-fsanitize=undefined,address','-Wno-attributes',str(S/'check.c'),'-o',str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0,p.stderr
p=subprocess.run([str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True);result=json.loads(p.stdout);(R/'check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
