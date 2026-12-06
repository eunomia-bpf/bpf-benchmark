from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/agenerr86');W=Path('/var/tmp/kprog-worktrees/kprog-agenerr86');S=Path('/var/tmp/kprog-tmp/agenerr86/check');S.mkdir(parents=True,exist_ok=True)
s=(W/'kprog/arm64/arm64_sim_local_bpf.h').read_text();a=s.index('static __always_inline __u64\narm64_sim_bpf_probe_load_into(');b=s.index('\n}',a)+2;new=s[a:b]
old=new.replace('''bpf_for(next, 0, 4095) {
                if ((__u32)next >= limit) break;
                dest->byte[(__u32)next] = (__u8)base;
            }''','''bpf_for(next, 0, limit)
                dest->byte[(__u32)next] = (__u8)base;''');assert old!=new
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
main='''int main(void) { struct arm64_sim_bpf_byte_span a,b; unsigned long cases=0;
for(unsigned limit=0;limit<4096;limit++) for(unsigned v=0;v<4;v++) {
 memset(&a,165,sizeof a);memset(&b,165,sizeof b);__u64 x=99,y=99;
 __s64 n=(__s64)(0x123450000000ULL|limit);__u64 byte=(__u64[]){0,1,255,0x123456789abcULL}[v];
 __u64 ra=before(&x,byte,n,4,&a),rb=after(&y,byte,n,4,&b);
 if(x!=y||ra!=rb||memcmp(&a,&b,sizeof a))return 1;
 for(unsigned i=0;i<4095;i++)if(b.byte[i]!=(i<limit?(__u8)byte:165))return 2;
 ++cases; }
 printf("{\\"status\\":\\"passed\\",\\"cases\\":%lu,\\"checks\\":[\\"exact byte prefix\\",\\"unchanged suffix\\",\\"return and output value\\",\\"all masked lengths\\"]}\\n",cases);}
'''
(S/'check.c').write_text(prefix+old.replace('arm64_sim_bpf_probe_load_into(','before(')+'\n'+new.replace('arm64_sim_bpf_probe_load_into(','after(')+'\n'+main)
p=subprocess.run(['clang-18','-O2','-Wno-unknown-attributes','-Wno-macro-redefined',str(S/'check.c'),'-o',str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL);assert p.returncode==0,p.stderr
p=subprocess.run([str(S/'check')],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True);result=json.loads(p.stdout);(R/'check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
