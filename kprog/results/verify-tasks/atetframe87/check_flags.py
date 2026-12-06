import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe87/kprog')
from arm64 import trusted_specializer as ts
from verifier_shaping import Arm64RangeProvenance
from arm64_target_contract import configured_target
obj=Arm64RangeProvenance.__new__(Arm64RangeProvenance);obj.isa=ts.gen
obj.insns=[ts.gen.NativeInsn(0x301c,'adds',('x2','x8','#0x8'),'')]
obj.nonstack_fills=set();obj.zero_tails={}
obj.intervals={0x301c:{'ARM64_X8':('value',48,25632,144,6291,True)}}
obj.allocator_targets={48:configured_target()}
lines=[];assert obj.append_access_range(lines,0,set())
assert 'WRITE_REG_PTR_TAG(ARM64_X2' in lines[1]
assert '__a64_n = 1; __a64_z = 0; __a64_c = 0; __a64_v = 0;' in lines[2]
target=configured_target();checks=[]
for address in [target['lower']+144,target['upper']+6291]:
 result=(address+8)&((1<<64)-1)
 flags=dict(n=result>>63,z=int(result==0),c=int(address+8>=1<<64),v=int(((~(address^8)&(address^result))>>63)&1))
 assert flags==dict(n=1,z=0,c=0,v=0)
 checks.append(dict(address=hex(address),result=hex(result),flags=flags))
Path('/workspaces/kprog-raw/atetframe87/flags-evidence.json').write_text(json.dumps(dict(lowered=lines,boundary_checks=checks),indent=2)+'\n')
print('ADDS destination pointer type and all four flags checked at configured interval endpoints')
