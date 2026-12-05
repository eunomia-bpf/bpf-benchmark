from pathlib import Path
import json
exec(Path('/workspaces/kprog-raw/arange79/map_source.py').read_text())
from verifier_shaping import Arm64RangeProvenance
insns=[i for i in next(iter(functions.values())) if 0xbc0<=i.addr<=0xbc8]
results=[]
for incoming,expected in [(set(),True),({0xbc4},False),({0xbc8},False)]:
 emitter=Arm64RangeProvenance(ts.gen,insns,incoming,{}, {},{i.addr for i in insns},{i.addr:i.addr+4 for i in insns},{},{},packet=False,bindings=[])
 out=[];fused=set();got=emitter.append_access_range(out,0,fused)
 assert got==expected,(incoming,out)
 if expected:
  assert fused=={0xbc4,0xbc8};assert 'ARM64_SIM_A64_CMP_BRANCH_AFTER' in '\n'.join(out);assert '\n'.join(out).count('ARM64_OP_STORE')==1
 results.append(dict(incoming=sorted(incoming),fused=got))
source=Path('/var/tmp/kprog-tmp/arange79/post-3JT6pR.c').read_text()
assert 'ARM64_COND_LS, arm64_l_c44_inline,' in source
assert 'ARM64_COND_LS, arm64_l_c44,' in source
assert source.count('0xbc0: CMP across a flag-preserving STR.')==2
for text in source.split('0xbc0: CMP across a flag-preserving STR.')[:-1]:
 assert '#define ARM64_SIM_STACK_POINTER_WRITE_BINDINGS(M) M(42,13)' in text[-1600:]
 assert '((__u64)(INDEX) == 42ULL)' in text[-1600:]
Path('/workspaces/kprog-raw/arange79/emitter-checks.json').write_text(json.dumps({'cases':results,'inline_and_fallback':'matched','slot42_binding':'M(42,13)'},indent=2)+'\n')
print('3 emitter cases matched; inline and fallback targets retained')
