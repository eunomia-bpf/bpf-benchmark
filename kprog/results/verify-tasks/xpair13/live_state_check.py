exec(open('/workspaces/kprog-raw/xpair13/check.py').read())
from verifier_shaping import append_x86_word_copy_dispatch
f=facts[int(sys.argv[1],16)] if len(sys.argv)>1 else facts[0x218e]
preamble=r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <linux/bpf.h>
#include <bpf_helpers.h>
static unsigned calls, errors;
static long fixture_probe(void *dst, unsigned size, const void *src) {
 unsigned fail=(errors >> (calls++ % 13))&1;
 if(fail) { memset(dst,0,size); return -1; }
 memcpy(dst,src,size); return 0;
}
#define bpf_probe_read_kernel fixture_probe
#include "kprog/x86/x86_sim_inline.h"
unsigned long native_lab_entry_input(unsigned int kind) { return 0; }
#undef NATIVE_LAB_ENTRY_INPUT
#define NATIVE_LAB_ENTRY_INPUT(K) 0ULL
'''
setup=r'''
 X86_SIM_ENTRY_RAW(0);
 memset(&__x86_local_gprs,0,sizeof(__x86_local_gprs));
 X86_SIM_BIND_INLINE();
 X86_SIM_L_WRITE_REG_PTR_TAG(X86_RBX, memory+128, source_tag);
 X86_SIM_L_WRITE_REG_PTR_TAG(X86_RDI, memory+128+delta, dest_tag);
 X86_SIM_L_WRITE_REG_WIDTH(X86_RBP,count,X86_WIDTH_32);
 X86_SIM_L_STACK_VALUES_SAVE(0,8,(void *)1234,X86_SIM_TAG_STACK);
'''
footer=r'''
x86_l_21a4:;
 for(unsigned r=0;r<16;++r) {
  out[r]=X86_SIM_L_READ_REG(r);
  if(r==X86_RBX || r==X86_RDI) out[r]=0;
 }
 out[16]=__x86_cf | (__x86_zf<<1) | (__x86_sf<<2) | (__x86_of<<3) | (__x86_pf<<4) | (__x86_af<<5);
 out[17]=calls;
 struct x86_sim_stack_value saved=X86_SIM_L_STACK_VALUES_READ(0,8);
 out[18]=saved.tag;
}
'''
import re
setup=re.sub(r'X86_RBX|X86_RDI|X86_RBP',lambda m:{'X86_RBX':f['source'],'X86_RDI':f['dest'],'X86_RBP':f['count']}[m[0]],setup)
footer=footer.replace('21a4',format(f['after'],'x')).replace('X86_RBX',f['source']).replace('X86_RDI',f['dest'])
setup=setup.replace(' X86_SIM_BIND_INLINE();', ' X86_SIM_BIND_INLINE();\n for(unsigned r=0;r<16;++r) X86_SIM_L_WRITE_REG_WIDTH(r,0xfedcba9876543200ULL+r,X86_WIDTH_64);\n __x86_cf=1; __x86_zf=1; __x86_sf=1; __x86_of=1; __x86_pf=1; __x86_af=1;')
setup+=f'\n X86_SIM_L_WRITE_REG_WIDTH({f["temp"]},0,X86_WIDTH_32);\n X86_SIM_L_WRITE_REG_WIDTH({f["counter"]},0,X86_WIDTH_32);\n'
parts=[preamble]
for candidate in (False, True):
 parts.append(f'static void run_{int(candidate)}(unsigned char *memory,unsigned count,int delta,unsigned source_tag,unsigned dest_tag,unsigned long long *out) {{\n'+setup)
 lines=[]
 if candidate:append_x86_word_copy_dispatch(lines,f,isa=isa)
 lines.append(f'x86_l_{f["window"][4].addr:x}:;')
 for i in f['window'][4:11]:isa.append_step(lines,i)
 lines.append(f'if (__x86_cf || __x86_zf) goto x86_l_{f["window"][4].addr:x};')
 parts.extend(['\n'.join(lines),footer])
parts.append(r'''
int main(void) {
 unsigned cases=0;
 for(unsigned n=8;n<=110;++n) for(int delta=-9;delta<=9;++delta)
 for(unsigned s=0;s<2;++s) for(unsigned d=0;d<2;++d)
 for(unsigned faults=0;faults<4;++faults) {
  unsigned char a[512],b[512]; unsigned long long x[19],y[19];
  for(unsigned k=0;k<512;++k) a[k]=b[k]=(k*13+7)%251;
  unsigned st=s?X86_SIM_TAG_MAP_VALUE:X86_SIM_TAG_SCALAR;
  unsigned dt=d?X86_SIM_TAG_MAP_VALUE:X86_SIM_TAG_SCALAR;
  errors=faults==0?0:faults==1?8191:faults==2?2730:5461;
  calls=0;run_0(a,n,delta,st,dt,x);
  calls=0;run_1(b,n,delta,st,dt,y);
  if(memcmp(a,b,512)||memcmp(x,y,sizeof x)) {
   fprintf(stderr,"mismatch n=%u delta=%d s=%u d=%u faults=%u\n",n,delta,s,d,faults);return 1;
  }
  ++cases;
 }
 printf("passed %u memory/register/flag/recovery/metadata comparisons\n",cases);
}
''')
import re
ops=sorted(set(re.findall(r'X86_SIM_RUN_OP\(\s*(X86_OP_\w+)', '\n'.join(parts))))
parts.insert(1,'\n'.join(f'X86_SIM_DECLARE_INSTRUCTION(__x86_instruction_{op}, {op})' for op in ops))
path=Path('/workspaces/kprog-raw/xpair13/dispatch_cases'+('-'+sys.argv[1] if len(sys.argv)>1 else '')+'.c');path.write_text('\n'.join(parts))
q=subprocess.run(['clang-18','-O1','-Wno-unknown-attributes','-I'+str(w),'-I'+str(w/'vendor/libbpf/src'),str(path),'-o','/var/tmp/kprog-tmp/xpair13/dispatch-cases'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
Path('/workspaces/kprog-raw/xpair13/dispatch-compile.log').write_text(q.stderr)
print('compile exit',q.returncode)
if q.returncode:print('\n'.join(q.stderr.splitlines()[:12]));sys.exit(q.returncode)
q=subprocess.run(['/var/tmp/kprog-tmp/xpair13/dispatch-cases'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
Path('/workspaces/kprog-raw/xpair13/dispatch-checks.log').write_text(q.stdout+q.stderr)
print((q.stdout+q.stderr)[:1000]);sys.exit(q.returncode)
