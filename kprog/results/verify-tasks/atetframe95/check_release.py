from pathlib import Path
import subprocess,json
W=Path('/var/tmp/kprog-worktrees/kprog-atetframe95');R=Path('/workspaces/kprog-raw/atetframe95');S=Path('/var/tmp/kprog-tmp/atetframe95')
texts=[subprocess.check_output(['git','show','3fbca09a9b:kprog/arm64/arm64_sim_local_bpf.h'],cwd=W,text=True),(W/'kprog/arm64/arm64_sim_local_bpf.h').read_text()]
header=r"""#include <stdint.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t __u32;typedef int64_t __s64;typedef uint8_t __u8;
#define ARM64_SIM_STACK_BIAS 496
#define ARM64_SIM_STACK_BYTES 496
#define KPROG_ARM64_STACK_WORDS(B) ((B)/8)
#define ARM64_SIM_TAG_SCALAR 0
#define ARM64_SIM_L_STACK_SP() current_sp
#define ARM64_SIM_L_UNSPECIFIED() (++reads)
#define ARM64_SIM_L_TAG_SET(W,T) do {tags[W]=T;tag_events[event_count++]=(W);} while(0)
static int64_t current_sp;static unsigned reads,event_count;static unsigned tag_events[62];static uint8_t tags[62];static struct {uint8_t b[496];} __a64_stack;
struct result {unsigned reads,event_count;unsigned events[62];uint8_t tags[62],bytes[496];};
"""
source=header
for n,text in enumerate(texts):
 body=text.split('#define ARM64_SIM_L_STACK_RELEASE(OLD)',1)[1].split('\n\n#define',1)[0]
 source+='#undef ARM64_SIM_L_STACK_RELEASE\n#define ARM64_SIM_L_STACK_RELEASE(OLD)'+body+'\n'
 source+=f'void version{n}(int64_t old,int64_t sp,struct result *out) {{current_sp=sp;reads=event_count=0;memset(tags,7,sizeof tags);memset(&__a64_stack,193,sizeof __a64_stack);ARM64_SIM_L_STACK_RELEASE(old);out->reads=reads;out->event_count=event_count;memcpy(out->events,tag_events,event_count*sizeof(unsigned));memcpy(out->tags,tags,sizeof tags);memcpy(out->bytes,__a64_stack.b,496);}}\n'
source+=r"""int main(void) {unsigned cases=0;for(int old=-500;old<=4;old++) for(int sp=-500;sp<=4;sp++){struct result a={0},b={0};version0(old,sp,&a);version1(old,sp,&b);assert(!memcmp(&a,&b,sizeof a));cases++;}printf("%u interval cases passed; ordered reads, bytes and tags match\n",cases);return 0;}"""
(S/'release-equivalence.c').write_text(source)
subprocess.run(['clang-18','-O2',str(S/'release-equivalence.c'),'-o',str(S/'release-equivalence')],stdin=subprocess.DEVNULL,check=True,capture_output=True)
p=subprocess.run([str(S/'release-equivalence')],stdin=subprocess.DEVNULL,check=True,capture_output=True,text=True)
(R/'release-equivalence.json').write_text(json.dumps(dict(cases=255025,passed=True,original_commit='3fbca09a9b',checks=['ordered independent environment reads','byte contents','tag values and update sequence'],stdout=p.stdout))+'\n');print(p.stdout)
