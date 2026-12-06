from pathlib import Path
import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe93/kprog')
from scalar_payload_layout import low_byte_discriminator_loads
from verifier_shaping import machine_blocks,register_effects,narrow_scalar_storage
base='  bb.0:\n    $w0 = LDW32 %stack.0, 0\n    STW32 $w0, %stack.1, 0\n    $w2 = LDW32 %stack.1, 0\n    $w2 = AND_ri_32 $w2, 255\n    JNE_ri_32 $w2, 4, %bb.1\n  bb.1:\n'
cases={'spill_chain':(base,[1,3]),'overwrite':(base.replace('    $w2 = LDW32','    $w0 = MOV_ri_32 1\n    STW32 $w0, %stack.1, 0\n    $w2 = LDW32'),[5]),'across_helper':(base.replace('    $w2 = LDW32','    JAL 113\n    $w2 = LDW32'),[1,4])}
rows=[]
for name,(body,want) in cases.items():
 got=sorted(low_byte_discriminator_loads(body,machine_blocks,register_effects));assert got==want,(name,got,want);rows.append(dict(name=name,loads=got,passed=True))
head="---\nname: test\nstack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\nbody:             |"
body='\n  bb.0:\n    $w0 = MOV_ri_32 1\n    STD $r0, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    $w2 = MOV_rr_32 $w2\n    $w2 = AND_ri_32 $w2, 255\n    JNE_ri_32 $w2, 4, %bb.1\n  bb.1:\n'
new,changed=narrow_scalar_storage(head+body);assert not changed and new==head+body
rows.append(dict(name='snapshot_survives_narrowing',passed=True))
Path('/workspaces/kprog-raw/xlsframe93/spill-demand-checks.json').write_text(json.dumps(rows,indent=2)+'\n');print('private-spill and snapshot checks',len(rows),'passed')
