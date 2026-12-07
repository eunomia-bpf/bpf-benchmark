import importlib.util,sys,subprocess
from pathlib import Path
from types import SimpleNamespace
w=Path('/var/tmp/kprog-worktrees/kprog-copyhelper208');raw=Path('/workspaces/kprog-raw/copyhelper207');tmp=Path('/var/tmp/kprog-tmp/copyhelper207');sys.path.insert(0,str(w/'kprog'))
import verifier_shaping as s
isa=SimpleNamespace(parse_mem_terms=lambda op:(op,'index',0,0),reg_info=lambda op:(op,64,0),append_step=lambda lines,i,indent='':lines.append(indent+('value=load(source+offset);' if i.kind=='load' else 'store(dest+offset,value);')))
lines=[]
s.append_x86_qword_copy_pair(lines,SimpleNamespace(operands=('value','source'),kind='load'),SimpleNamespace(operands=('dest','value'),kind='store'),'index',isa=isa,offset='offset',source_address='(source+offset)')
code=r'''
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;
#define X86_SIM_TAG_MAP_VALUE 6
#define X86_WIDTH_64 8
#define X86_SIM_L_REG_TAG(R) R##_tag
#define X86_SIM_L_READ_REG_PTR(R) R
#define X86_SIM_L_READ_REG(R) R
#define X86_SIM_L_WRITE_REG_WIDTH(R,V,W) (R=(V))
#define KPROG_PTR_ADD64_BITS(B,O) ((B)+(O))
#define KPROG_X86_MEM_LOAD(A,W) load(A)
#define KPROG_X86_MEM_STORE(A,W,V) store(A,V)
static char trace[64]; static unsigned nt;
static uint64_t load(unsigned char *p) { uint64_t v;trace[nt++]='L';memcpy(&v,p,8);return v; }
static void store(unsigned char *p,uint64_t v) { trace[nt++]='S';memcpy(p,&v,8); }
static void pair(unsigned char *source,unsigned char *dest,unsigned offset,unsigned source_tag,unsigned dest_tag) {
uint64_t value=0;
'''+ '\n'.join(lines)+r'''
}
int main(void) {
unsigned tags[]={0,1,2,3,4,6};unsigned tests=0;
for(unsigned si=0;si<6;si++)for(unsigned di=0;di<6;di++)for(unsigned overlap=0;overlap<3;overlap++) {
unsigned char actual[96],expected[96];for(unsigned i=0;i<96;i++)actual[i]=expected[i]=(i*17+3)&255;
unsigned displacement=overlap*8;nt=0;
for(unsigned at=0;at<24;at+=8) {
 uint64_t v;memcpy(&v,expected+at,8);memcpy(expected+displacement+at,&v,8);
 pair(actual,actual+displacement,at,tags[si],tags[di]);
}
if(memcmp(actual,expected,96)||nt!=6||memcmp(trace,"LSLSLS",6))return 1;
tests++;
}
printf("independent domains: %u ordered and overlapping copy cases passed\n",tests);return 0;
}
'''
(tmp/'domains.c').write_text(code)
subprocess.run(['cc','-Wall','-Werror','-O2',str(tmp/'domains.c'),'-o',str(tmp/'domains')],check=True,stdin=subprocess.DEVNULL)
subprocess.run([str(tmp/'domains')],check=True,stdin=subprocess.DEVNULL)
for source in range(256):
 old=((0x06043210 >> ((source & 15)*4)) & 15)*(((source-16)&0xffffffff)>>31)
 new=source if 1<=source<=4 or source==6 else 0
 assert old==new,(source,old,new)
print('all 256 tag encodings retain the same masked-add domain')
for file in ['kprog/verifier_shaping.py','kprog/x86/micro-prog/generate_micro_sim_proofs.py']:
 compile((w/file).read_text(),file,'exec')
print('Python syntax passed')
