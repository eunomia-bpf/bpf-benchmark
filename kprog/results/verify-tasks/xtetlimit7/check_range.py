from pathlib import Path
import re,subprocess,json
source=Path('kprog/verifier_range_shaping.h').read_text()
names=['X86_SIM_L_SV_CLEAR_ONE','X86_SIM_L_STACK_VALUES_CLEAR','X86_SIM_L_SV_ERASE_ONE','X86_SIM_L_SV_RANGE','X86_SIM_L_STACK_VALUES_ERASE_BYTES']
macros=[]
for name in names:
 m=re.search(r'^#define '+name+r'\([^\n]*(?:\n(?<=\\\n)[^\n]*)*',source,re.M)
 # Collect a macro's complete backslash-continued definition directly.
 lines=source.splitlines();start=next(i for i,l in enumerate(lines) if l.startswith('#define '+name+'('));j=start
 while lines[j].endswith('\\'):j+=1
 macros.extend(lines[start:j+1])
prefix="""#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef int64_t __s64; typedef uint64_t __u64;
static unsigned tags[64],expected[64];static uintptr_t ptrs[64];
#define X86_SIM_TAG_SCALAR 0
#define X86_SIM_L_SV_TAG_SET(I,T) (tags[I]=(T))
#define X86_SIM_L_SV_PTR(I) ptrs[I]
#define EACH_(M,N) M(N)
"""
prefix+='#define X86_SIM_L_SV_EACH(M) '+ ' '.join('M('+str(i)+')' for i in range(64))+'\n'
body="""
int main(void) {
 unsigned cases=0;
 for(int off=-16;off<528;off++) for(unsigned n=0;n<=528;n++) {
  for(unsigned i=0;i<64;i++) {tags[i]=expected[i]=i+1;ptrs[i]=i+1;}
  for(unsigned b=0;b<n;b++) {int cell=(off+(int)b)>>3;if(cell>=0&&cell<64)expected[cell]=0;}
  X86_SIM_L_STACK_VALUES_ERASE_BYTES(off,n);
  for(unsigned i=0;i<64;i++) if(tags[i]!=expected[i] || ptrs[i]!=(expected[i]?i+1:0)) return 1;
  cases++;
 }
 printf("%u\\n",cases);return 0;
}
"""
temp=Path('/var/tmp/kprog-tmp/xtetlimit7-check');c=temp/'range.c';c.write_text(prefix+'\n'.join(macros)+'\n'+body)
p=subprocess.run(['cc','-O2',str(c),'-o',str(temp/'range')],capture_output=True,text=True)
if p.returncode:raise SystemExit(p.stderr[:1600])
p=subprocess.run([str(temp/'range')],capture_output=True,text=True)
record=dict(status='pass' if not p.returncode else 'fail',cases=int(p.stdout.strip() or 0),offset_range=[-16,527],byte_count_range=[0,528],method='Compare actual range-erasure macros with the union of individual byte cells, including pointers')
Path('/workspaces/kprog-raw/xtetlimit7/range-check.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record));p.check_returncode()
