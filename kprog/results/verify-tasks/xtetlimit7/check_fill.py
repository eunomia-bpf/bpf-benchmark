from pathlib import Path
import subprocess,json
r=Path('/workspaces/kprog-raw/xtetlimit7');temp=Path('/var/tmp/kprog-tmp/xtetlimit7-check')
def macro(s,name):
 lines=s.splitlines();i=next(i for i,l in enumerate(lines) if l.startswith('#define '+name+'('));j=i
 while lines[j].endswith('\\'):j+=1
 return '\n'.join(lines[i:j+1])+'\n'
header=Path('kprog/x86/x86_sim_local_bpf.h').read_text()
old=subprocess.check_output(['git','show','8d82a2b6ef:kprog/x86/x86_sim_local_bpf.h'],text=True)
common="""#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t __u8; typedef uint32_t __u32; typedef uint64_t __u64;typedef int64_t __s64;
static unsigned char mem[96];static unsigned tags[12],seq;
#define X86_SIM_TAG_STACK 1
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_L_STACK_INDEX(O) (O)
#define X86_SIM_L_STACK_SP() 12
#define X86_SIM_L_EFFECTIVE_WIDTH(W) (W)
#define X86_SIM_L_UNSPECIFIED() (++seq)
#define X86_SIM_L_STACK_VALUES_CLEAR() memset(tags,0,sizeof(tags))
#define X86_SIM_L_STACK_VALUES_ERASE(O,W) do {for(unsigned z=0;z<(W);z++)tags[((O)+z)/8]=0;}while(0)
#define X86_SIM_L_STACK_VALUES_ERASE_BYTES(O,W) X86_SIM_L_STACK_VALUES_ERASE(O,W)
#define KPROG_X86_MEM_STORE(A,W,V) (*(unsigned char *)(A)=(unsigned char)(V))
"""
for mode,h in [('old',old),('new',header)]:
 code=common
 if mode=='new':code+=macro(h,'X86_SIM_L_STORE_ADDR_VALUE_OFFSET')
 code+=macro(h,'X86_SIM_L_STORE_ADDR_TAGGED_OFFSET')
 code+="""
int main(void) {
 unsigned long hash=0,cases=0;
 for(unsigned off=0;off<64;off++)for(unsigned n=0;n<=32;n++)for(unsigned tag=0;tag<3;tag++){
  memset(mem,0xa5,sizeof(mem));for(unsigned z=0;z<12;z++)tags[z]=z+1;seq=0;
"""
 if mode=='new':code+="""
  if(n){if(tag==X86_SIM_TAG_STACK)X86_SIM_L_STACK_VALUES_ERASE_BYTES(off,n);else if(tag==X86_SIM_TAG_SCALAR)X86_SIM_L_STACK_VALUES_CLEAR();}
  for(unsigned b=0;b<n;b++)X86_SIM_L_STORE_ADDR_VALUE_OFFSET(mem+off+b,1,0x6b,tag,off+b);
"""
 else:code+='  for(unsigned b=0;b<n;b++)X86_SIM_L_STORE_ADDR_TAGGED_OFFSET(mem+off+b,1,0x6b,tag,off+b);\n'
 code+="""
  for(unsigned z=0;z<96;z++)hash=hash*33+mem[z];
  for(unsigned z=0;z<12;z++)hash=hash*33+tags[z];
  hash=hash*33+seq;cases++;
 }printf("%u %lu\\n",cases,hash);return 0;
}
"""
 c=temp/(mode+'.c');c.write_text(code)
 p=subprocess.run(['cc','-O2',str(c),'-o',str(temp/mode)],capture_output=True,text=True)
 if p.returncode:raise SystemExit(p.stderr[:1200])
outputs={m:subprocess.check_output([str(temp/m)],text=True).strip() for m in ['old','new']}
rec=dict(status='pass' if outputs['old']==outputs['new'] else 'fail',cases=6336,outputs=outputs,method='Compile actual old and new store macros; compare fill bytes, tags, and released-stack observations across offsets, lengths and destination tags')
(r/'fill-check.json').write_text(json.dumps(rec,indent=2));print(json.dumps(rec))
if rec['status']!='pass':raise SystemExit(1)
