from pathlib import Path
import subprocess,json
R=Path('/workspaces/kprog-raw/xtetlimit15');W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit15');H='kprog/x86/x86_sim_local_bpf.h'
def macro(s):return s[s.index('#define X86_SIM_L_SET_LOGIC_FLAGS('):s.index('#define X86_SIM_L_SET_POPCNT_FLAGS(')]
old=macro(subprocess.check_output(['git','show','4068970e29:'+H],cwd=W,text=True));source=(W/H).read_text();new=macro(source)
a=source.index('            /* OR32 has a scalar result;');b=source.index('            if ((DST)',a)
block=source[a:b].replace('__x86_l_alu','3').replace('X86_ALU_OR','3').replace('__x86_l_width','(WIDTH)').replace('X86_WIDTH_32','4').replace('__x86_l_result','(RESULT)')
new=new.replace('\t} while (0)',block+'\t} while (0)')

prefix='''#include <stdint.h>
#include <stdio.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
static __u64 x86_apply_width(__u64 v,__u8 w){return w==8?v:v&((1ULL<<(8*w))-1);}
static __u32 x86_width_bits(__u8 w){return 8*w;}
#include "kprog/formal/generated/x86_logic_flags.h"
#include "kprog/formal/generated/x86_parity.h"
'''
# Use the same parity primitive that the simulator includes.
parity=[p for p in (W/'kprog/formal/generated').glob('*.h') if '#define KPROG_X86_PARITY(' in p.read_text()]
assert len(parity)==1
prefix=prefix.replace('kprog/formal/generated/x86_parity.h',str(parity[0].relative_to(W)))
func='''static unsigned FUNC(__u64 v,__u8 w){__u8 __x86_cf=7,__x86_zf=7,__x86_sf=7,__x86_of=7,__x86_pf=7;X86_SIM_L_SET_LOGIC_FLAGS(v,w);return __x86_cf|(__x86_zf<<1)|(__x86_sf<<2)|(__x86_of<<3)|(__x86_pf<<4);}
'''
s=prefix+old+func.replace('FUNC','before')+'#undef X86_SIM_L_SET_LOGIC_FLAGS\n'+new+func.replace('FUNC','after')+'''
int main(void){unsigned long n=0;uint64_t x=1;for(unsigned w=1;w<=8;w*=2){for(unsigned i=0;i<65536;i++){if(before(i,w)!=after(i,w))return 1;n++;}for(unsigned i=0;i<100000;i++){x^=x<<13;x^=x>>7;x^=x<<17;if(before(x,w)!=after(x,w))return 2;n++;}uint64_t edge[]={0,1,UINT64_MAX,1ULL<<63,(1ULL<<63)-1};for(unsigned i=0;i<5;i++){if(before(edge[i],w)!=after(edge[i],w))return 3;n++;}}printf("%lu\\n",n);}
'''
p=Path('/var/tmp/kprog-tmp/xtetlimit15/flags.c');p.write_text(s);exe=p.with_suffix('')
subprocess.run(['clang-18','-O2','-Wall','-Werror','-I'+str(W),str(p),'-o',str(exe)],check=True)
n=int(subprocess.check_output([str(exe)],text=True));(R/'flag-check.json').write_text(json.dumps({'equal_cases':n,'width_bytes':[1,2,4,8],'checked_flags':['CF','ZF','SF','OF','PF'],'compiler':'clang-18 -O2 -Wall -Werror'},indent=2));print('flag cases equal:',n)
