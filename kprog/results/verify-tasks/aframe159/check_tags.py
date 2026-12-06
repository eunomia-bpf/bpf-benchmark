from pathlib import Path
import subprocess,json
r=Path('/workspaces/kprog-raw/aframe159');w=Path('/var/tmp/kprog-worktrees/kprog-aframe159')
s=(w/'kprog/verifier_range_shaping.h').read_text();s=s[s.index('#define ARM64_SIM_L_TAG_EXTRA_WORD'):s.index('/* Architectural bytes')]
pre='''#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t __u64;typedef uint32_t __u32;typedef uint8_t __u8;
typedef __u64 arm64_sim_tag_word __attribute__((may_alias));
#define KPROG_ARM64_STACK_TAG_SLOTS(C) (((C)+7U)/8U)
'''
post='''
#undef ARM64_SIM_L_TAG_ZERO_MASK
#define ARM64_SIM_L_TAG_ZERO_MASK(V) ((__u64)(V)==0?~0ULL:0ULL)
int main(void) {
 __u8 __a64_stack_tag[ARM64_SIM_TAG_STORAGE_BYTES(ARM64_SIM_STACK_BYTES)] __attribute__((aligned(8)));
 __u8 expected[KPROG_ARM64_STACK_TAG_SLOTS(ARM64_SIM_STACK_BYTES)];
 memset(__a64_stack_tag,0xA5,sizeof(__a64_stack_tag));
 for(unsigned i=0;i<sizeof(expected);i++){ __u8 t; ARM64_SIM_L_TAG_GET_INTO(t,i);expected[i]=t; }
 unsigned updates=0,reads=0;
 for(unsigned round=0;round<4;round++) for(unsigned i=0;i<sizeof(expected);i++) for(unsigned tag=0;tag<16;tag++) {
  unsigned at=(i+round*7U)%sizeof(expected);
  __u8 before[sizeof(__a64_stack_tag)]; memcpy(before,__a64_stack_tag,sizeof(before));
  ARM64_SIM_L_TAG_SET(at,tag);expected[at]=tag;
  unsigned wn=ARM64_SIM_L_TAG_WORD_NUMBER(at);
  for(unsigned j=0;j<sizeof(before);j++) if(j/8U!=wn && before[j]!=__a64_stack_tag[j]) return 2;
  for(unsigned j=0;j<sizeof(expected);j++){__u8 got;ARM64_SIM_L_TAG_GET_INTO(got,j);if(got!=expected[j]) return 1;reads++;}
  updates++;
 }
 printf("%u %u %zu\\n",updates,reads,sizeof(__a64_stack_tag));return 0;
}
'''
rows=[]
for cap in [8,64,72,80,128,136,152,160,168,192,200,256,400,512,1024]:
 p=r/'check_tags.c';p.write_text(pre+f'#define ARM64_SIM_STACK_BYTES {cap}U\n'+s+post)
 subprocess.run(['cc','-O2',str(p),'-o','/var/tmp/kprog-tmp/aframe159/check_tags'],check=True,stdin=subprocess.DEVNULL)
 out=subprocess.check_output(['/var/tmp/kprog-tmp/aframe159/check_tags'],stdin=subprocess.DEVNULL,text=True).strip()
 rows.append({'capacity':cap,'result':out})
(r/'tag-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
print('passed',len(rows),'capacities;',sum(int(x['result'].split()[0]) for x in rows),'updates;',sum(int(x['result'].split()[1]) for x in rows),'sibling reads')
