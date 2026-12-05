import json,sys
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper57/kprog')
from verifier_shaping import split_scalar_storage
head='stack:\n  - { id: 0, type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\nbody:             |\n'
def check(code,want):
 text,changes=split_scalar_storage(head+code)
 assert bool(changes)==want,(code,changes)
 if want:assert 'size: 4,' in text and '%stack.1' in text
check('  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    STW32 $w3, %stack.0, 0\n    $w4 = LDW32 %stack.0, 0\n',True)
check('  bb.0:\n    STD $r1, %stack.0, 0\n    $w2 = LDW32 %stack.0, 0\n',False)
check('  bb.0:\n    STD $r1, %stack.0, 0\n    STW32 $w2, %stack.0, 0\n    $r3 = LDD %stack.0, 0\n',False)
check('  bb.0:\n    successors: %bb.1, %bb.2\n    STD $r1, %stack.0, 0\n  bb.1:\n    successors: %bb.2\n    STW32 $w2, %stack.0, 0\n  bb.2:\n    $r3 = LDD %stack.0, 0\n',False)
check('  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = MOV_rr %stack.0\n    STW32 $w3, %stack.0, 0\n    $w4 = LDW32 %stack.0, 0\n',False)
Path('/workspaces/kprog-raw/copyhelper57/split-unit-check.json').write_text(json.dumps(dict(checks=5,status='passed')))
print('width-lifetime checks: 5 passed')
