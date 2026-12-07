import importlib.util,json,subprocess,tempfile
from pathlib import Path
W=Path('/var/tmp/kprog-worktrees/kprog-copyhelper181')
import sys
sys.path.insert(0,str(W/'kprog'))
spec=importlib.util.spec_from_file_location('shaping',W/'kprog/verifier_shaping.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
header=Path('/workspaces/repository/vendor/libbpf/src/bpf_helpers.h').read_text();start=header.index('#define bpf_for(');old=header[start:header.index('#endif',start)]
new=g.x86_masked_copy_iterator('position','bound')
preamble=r"""#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
struct bpf_iter_num { int next, end; };
static int destroys;
static int bpf_iter_num_new(struct bpf_iter_num *p,int start,int end) { p->next=start;p->end=end;return 0; }
static int *bpf_iter_num_next(struct bpf_iter_num *p) { static int current;if(p->next>=p->end)return 0;current=p->next++;return &current; }
static void bpf_iter_num_destroy(struct bpf_iter_num *p) { (void)p;destroys++; }
"""
body=r"""uint64_t offset=((uint32_t)position & 511U); if(offset>=512)abort(); data[offset+1]=data[offset];visits++;if(position==cutoff)break; } return visits; }
"""
source=preamble+old+'\nstatic int original(int bound,int cutoff,uint64_t *data) { int visits=0,position; bpf_for(position,0,bound) { '+body
source+='static int changed(int bound,int cutoff,uint64_t *data) { int visits=0,position; '+new+body
source+=r"""
int main(void) { unsigned cases=0; uint64_t a[513],b[513];
for(int n=0;n<=511;n++)for(int mode=0;mode<4;mode++) {
 int cutoff=mode==0?-1:mode==1?0:mode==2?n/2:n-1;
 for(int i=0;i<513;i++) a[i]=b[i]=(uint64_t)i*0x1122334455667789ULL;
 destroys=0;int x=original(n,cutoff,a);if(destroys!=1)abort();
 destroys=0;int y=changed(n,cutoff,b);if(destroys!=1 || x!=y || memcmp(a,b,sizeof(a)))abort();cases++;
}
printf("{\"iterator_cases\":%u,\"cleanup_once\":true,\"ordered_overlap_bytes_equal\":true}\n",cases);return 0; }
"""
scratch=Path('/var/tmp/kprog-tmp/copyhelper182');scratch.mkdir(parents=True,exist_ok=True);c=scratch/'iterator-check.c';c.write_text(source);exe=scratch/'iterator-check'
subprocess.run(['cc','-O2','-std=gnu11','-fsanitize=undefined,address',str(c),'-o',str(exe)],check=True,stdin=subprocess.DEVNULL)
r=subprocess.run([str(exe)],check=True,capture_output=True,text=True,stdin=subprocess.DEVNULL);print(r.stdout.strip())
