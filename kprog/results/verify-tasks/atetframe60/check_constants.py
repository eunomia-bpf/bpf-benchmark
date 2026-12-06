"""Check constant reconstruction after full-width tag-cell preservation."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import verifier_shaping as shaping

header = '''--- |
  @__a64_stack = internal global [8 x i64] zeroinitializer

---
name: trusted
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 4, alignment: 4,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
'''
body = '''  bb.0:
    successors: %bb.1, %bb.2
    JEQ_ri $r0, 0, %bb.2
  bb.1:
    successors: %bb.3
    $w1 = MOV_ri_32 1
    STW32 $w1, %stack.0, 0
    JMP %bb.3
  bb.2:
    successors: %bb.3
    $w1 = MOV_ri_32 1
    STW32 $w1, %stack.0, 0
    JMP %bb.3
  bb.3:
    $w2 = LDW32 %stack.0, 0
    RET implicit $r2
'''
rows = [dict(storage=0, scalar=True, context_tag=True)]
def check(text):
    return shaping.externalize_scalar_spill_components(header + text, rows)

out, summary = check(body)
assert summary['constants'] == [dict(slot=0, value=1)]
assert '%stack.0' not in out and '$r2 = LD_imm64 1' in out
mixed = body.replace('  bb.2:\n    successors: %bb.3\n    $w1 = MOV_ri_32 1',
                     '  bb.2:\n    successors: %bb.3\n    $w1 = MOV_ri_32 2')
assert check(mixed)[1]['constants'] == []
uninitialized = body.replace('  bb.2:\n    successors: %bb.3\n    $w1 = MOV_ri_32 1\n    STW32 $w1, %stack.0, 0',
                             '  bb.2:\n    successors: %bb.3')
assert check(uninitialized)[1]['constants'] == []
print(json.dumps(dict(status='pass', cases=3, checks=['equal constants at CFG join',
      'distinct constants retained', 'uninitialized predecessor retained'])))
