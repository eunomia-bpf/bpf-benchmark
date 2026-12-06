from pathlib import Path
import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe85/kprog')
from verifier_shaping import rematerialize_frame_constants as transform
header="""---
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
"""
def definition(value=7):return f'    $r1 = MOV_ri {value}\n    STD $r1, %stack.0, 0\n'
def join(a,b):return f'  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n{a}  bb.2:\n    successors: %bb.3\n{b}  bb.3:\n    $r2 = LDD %stack.0, 0\n    RET $r2\n'
def linear(body):return '  bb.0:\n'+body+'    $r2 = LDD %stack.0, 0\n    RET $r2\n'
cases=[('equal_join',join(definition(),definition()),1),('different_join',join(definition(),definition(9)),0),('missing_join',join(definition(),''),0),('immediate',linear('    STD_imm -1, %stack.0, 0\n'),1),('constant32',linear('    $w1 = MOV_ri_32 -1, implicit-def $r1\n    STD $r1, %stack.0, 0\n'),1),('clobber',linear('    $r1 = MOV_ri 7\n    $r1 = LDD $r3, 0\n    STD $r1, %stack.0, 0\n'),0),('call_clobber',linear('    $r1 = MOV_ri 7\n    JAL 1, implicit-def $r1\n    STD $r1, %stack.0, 0\n'),0),('unknown',linear('    STD $r1, %stack.0, 0\n'),0),('volatile',linear(definition()).replace('STD $r1, %stack.0, 0','STD $r1, %stack.0, 0 :: (volatile store (s64))'),0),('address',linear(definition('@global').replace('MOV_ri','LD_imm64')),1),('escaping',linear(definition())+'    $r3 = FI_ri %stack.0, 0\n',0),('partial',linear(definition()+'    STW32 $w3, %stack.0, 0\n'),0),('loop_entry_missing','  bb.0:\n    successors: %bb.1\n  bb.1:\n    successors: %bb.1\n    $r2 = LDD %stack.0, 0\n'+definition(),0),('loop_known','  bb.0:\n    successors: %bb.1\n'+definition()+'  bb.1:\n    successors: %bb.1\n    $r2 = LDD %stack.0, 0\n'+definition(),1),('mixed_lifetimes',linear(definition()+'    $r3 = LDD %stack.0, 0\n    STD $r4, %stack.0, 0\n'),1)]
rows=[]
for name,body,count in cases:
 out,changes=transform(header+body)
 reloads=[c for c in changes if c.get('kind') != 'dead_store']
 assert len(reloads)==count,(name,len(reloads),count)
 if name=='constant32':assert '$r2 = LD_imm64 4294967295' in out
 if name=='mixed_lifetimes':assert 'STD $r4' in out and 'STD $r1' not in out and '$r2 = LDD %stack.0' in out
 if count and name not in ('mixed_lifetimes','loop_known'):assert '%stack.0' not in out
 rows.append(dict(case=name,reloads=count,passed=True))
Path('/workspaces/kprog-raw/xlsframe85/reaching-checks.json').write_text(json.dumps(rows,indent=2)+'\n');print(len(rows),'reaching-value checks passed')
