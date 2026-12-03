from pathlib import Path
import subprocess,json,random
root=Path('/var/tmp/kprog-worktrees/kprog-aframe12')
s=(root/'kprog/arm64/arm64_sim_local_bpf.h').read_text()
a=s.index('#define ARM64_SIM_L_SCALAR_STACK_INVALIDATE()');b=s.index('\n#else',a)
text='''#include <stdint.h>
typedef uint64_t __u64; typedef uint32_t __u32; typedef uint64_t arm64_sim_tag_word;
#define ARM64_SIM_TAG_STORAGE_BYTES(N) 8
#define ARM64_SIM_STACK_BYTES 64
#define ARM64_SIM_STACK_SAVED_SCALAR 11U
#define ARM64_SIM_L_TAG_WORD_PTR(I) (&word)
'''+s[a:b]+'''
uint64_t trial(uint64_t word) {ARM64_SIM_L_SCALAR_STACK_INVALIDATE(); return word;}
'''
p=Path('/var/tmp/kprog-tmp/aframe12');p.mkdir(exist_ok=True,parents=True)
(p/'tag-check.c').write_text(text)
subprocess.run(['cc','-shared','-fPIC','-O2',str(p/'tag-check.c'),'-o',str(p/'tag-check.so')],check=True)
import ctypes
f=ctypes.CDLL(str(p/'tag-check.so')).trial;f.argtypes=[ctypes.c_uint64];f.restype=ctypes.c_uint64
cases=[]
for lane in range(8):
 for value in range(256):
  for neighbor in [0,1,10,11,12,127,128,255]:
   cases.append(sum((value if i==lane else neighbor)<<(8*i) for i in range(8)))
rng=random.Random(12);cases.extend(rng.getrandbits(64) for _ in range(100000))
for word in cases:
 expected=sum((0 if ((word>>(8*i))&255)==11 else ((word>>(8*i))&255))<<(8*i) for i in range(8))
 assert f(word)==expected,(hex(word),hex(f(word)),hex(expected))
Path('/workspaces/kprog-raw/aframe/aframe12-tag-check.json').write_text(json.dumps(dict(passed=len(cases),byte_values=256,lanes=8,neighbor_values=8,random_words=100000))+'\n')
print('tag comparisons',len(cases))
