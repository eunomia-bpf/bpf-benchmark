"""Check frame-root rematerialization, invalidation and integer boundaries."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from verifier_shaping import rematerialize_frame_values
fixture = '''---
name: test
stack:
  - { id: 0, type: spill-slot, offset: 0, size: 8, alignment: 8 }
  - { id: 1, type: spill-slot, offset: 0, size: 8, alignment: 8 }
body:             |
  bb.0:
    successors: %bb.1
    STD $r1, %stack.0, 0
    $r2 = LDD %stack.0, 0
    $w3 = COPY $w2, implicit-def $r3
    $w3 = ADD_ri_32 killed $w3, -1
    STD $r3, %stack.1, 0
    JMP %bb.1
  bb.1:
    $r4 = LDD %stack.1, 0
    $r0 = COPY $r4
    RET implicit $r0
'''
new, changes = rematerialize_frame_values(fixture)
assert changes == [dict(slot=1, root=0, offset=-1, bits=32)]
assert '%stack.1' not in new
assert '$w4 = LDW32 %stack.0, 0' in new
assert '$w4 = ADD_ri_32 killed $w4, -1' in new
for value in (0, 1, 4095, 4096, 2**32-1, 2**32, 2**64-1):
    original = ((value & 0xffffffff) - 1) & 0xffffffff
    reconstructed = ((value & 0xffffffff) + changes[0]['offset']) & 0xffffffff
    assert original == reconstructed
mutated = fixture.replace('  bb.1:\n', '  bb.1:\n    STD $r9, %stack.0, 0\n')
assert rematerialize_frame_values(mutated)[1] == []
escaped = fixture.replace('    STD $r1,', '    $r9 = MOV_rr %stack.0\n    STD $r1,')
assert rematerialize_frame_values(escaped)[1] == []
# A real bypass starts before the spill in a separate entry block.
bypass = fixture.replace('  bb.0:', '  bb.2:\n    successors: %bb.0, %bb.1\n    JEQ_ri $r0, 0, %bb.1\n    JMP %bb.0\n  bb.0:')
assert rematerialize_frame_values(bypass)[1] == []
print('rematerialization checks: reconstruction, 7 integer boundaries, root mutation, escaped root, bypass passed')
