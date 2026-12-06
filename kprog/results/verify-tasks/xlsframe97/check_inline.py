from pathlib import Path
import subprocess
W=Path('/var/tmp/kprog-worktrees/kprog-xlsframe97');R=Path('/workspaces/kprog-raw/xlsframe97');S=Path('/var/tmp/kprog-tmp/xlsframe97/unit');S.mkdir(parents=True,exist_ok=True)
h=(W/'kprog/x86/verifier_shaping.h').read_text();body=h[h.index('static __always_inline __u64\nx86_sim_bpf_copy_scalar8_iter'):h.rindex('#endif')]
pre=r'''
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#define __always_inline inline __attribute__((always_inline))
#define __noinline __attribute__((noinline))
typedef uint8_t __u8;typedef uint32_t __u32;typedef uint64_t __u64;
struct bpf_iter_num {int i,n;};
static uint64_t trace;static int fault,stop;
static void event(uint64_t x){trace=trace*131+x;}
static void bpf_iter_num_new(struct bpf_iter_num *p,int a,int b){p->i=a-1;p->n=b;event(1);}
static int *bpf_iter_num_next(struct bpf_iter_num *p){++p->i;event(2);return p->i<p->n&&(stop<0||p->i<stop)?&p->i:0;}
static void bpf_iter_num_destroy(struct bpf_iter_num *p){event(3);}
static unsigned char src[256];
static long bpf_probe_read_kernel(void *p,unsigned n,const void *q){int i=(const unsigned char*)q-src;event(4+i*7);*(unsigned char*)p=i==fault?0:*(unsigned char*)q;return i==fault?-1:0;}
'''
text=pre+body.replace('x86_sim_bpf_copy_scalar8_iter','inlined')+body.replace('__always_inline','__noinline').replace('x86_sim_bpf_copy_scalar8_iter','separate')+r'''
int main(void){unsigned cases=0;for(unsigned bound=0;bound<=256;bound++)for(int zero=-1;zero<(int)bound;zero++)for(int mode=0;mode<3;mode++){
memset(src,0x42,sizeof(src));if(zero>=0)src[zero]=0;fault=mode==1?zero:-1;stop=mode==2?zero:-1;
unsigned char a[256],b[256];memset(a,0x6a,256);memset(b,0x6a,256);trace=0;
uint64_t av=separate(a,(uintptr_t)src,bound),at=trace;trace=0;uint64_t bv=inlined(b,(uintptr_t)src,bound);
if(av!=bv||at!=trace||memcmp(a,b,256))return 1;cases++;
}printf("%u inline/separate iterator differential cases passed\n",cases);return 0;}
'''
(S/'check.c').write_text(text)
for args in [['cc','-w','-O2',str(S/'check.c'),'-o',str(S/'check')],[str(S/'check')]]:
 p=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,text=True);assert p.returncode==0,p.stderr;print(p.stdout.strip())
(R/'inline-check-evidence.json').write_text(__import__('json').dumps(dict(cases=99459,body_identical=True,covered=['return value','destination bytes','helper event order','recovered read fault','early iterator exhaustion']),indent=2)+'\n')
