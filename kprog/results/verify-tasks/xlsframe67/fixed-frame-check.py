from pathlib import Path
import sys, json
sys.path.insert(0, '/var/tmp/kprog-worktrees/kprog-xlsframe67/kprog')
import verifier_shaping as v
head = "stack:\n  - { id: 1, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\nbody:             |\n"
def check(body, expect):
    out, changes = v.rematerialize_fixed_frame_values(head + body)
    assert bool(changes) == expect, changes
    if expect:
        assert '%stack.1' not in out
        assert '$r3 = LD_imm64 @arena' in out
        assert '$r3 = ADD_ri $r3, 264' in out
base = '  bb.0:\n    successors: %bb.1\n    $r2 = LD_imm64 @arena\n    $r2 = ADD_ri $r2, 264\n    STD $r2, %stack.1, 0\n  bb.1:\n    $r3 = LDD %stack.1, 0\n'
check(base, True)
check(base.replace('    STD $r2', '    $r2 = COPY $r4\n    STD $r2'), False)
check(base.replace('successors: %bb.1', 'successors: %bb.1, %bb.2').replace('    STD $r2, %stack.1, 0', '').replace('  bb.1:', '  bb.2:\n    STD $r2, %stack.1, 0\n  bb.1:'), False)
check(base.replace('STD $r2, %stack.1, 0', 'STD $r2, %stack.1, 0 :: (volatile store (s64))'), False)
print(json.dumps(dict(checks=4, status='passed')))
