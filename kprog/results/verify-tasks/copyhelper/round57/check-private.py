import importlib.util,json
from pathlib import Path
spec=importlib.util.spec_from_file_location('shaping','/var/tmp/kprog-worktrees/kprog-copyhelper57/kprog/verifier_shaping.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
head='stack:\n'+''.join('  - { id: %d, type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\n'%n for n in (0,1))
def apply(lines):return m.reuse_frame_storage(head+'body:             |\n'+lines)[0]
a=apply('  bb.0:\n    STD $r1, %stack.0, 0\n    STD $r2, %stack.0, 0\n    $r3 = LDD %stack.0, 0\n    STD $r4, %stack.1, 0\n')
assert 'STD $r1' not in a and 'STD $r4' not in a and 'STD $r2' in a
b=apply('  bb.0:\n    successors: %bb.1, %bb.2\n    STD $r1, %stack.0, 0\n  bb.1:\n    $r2 = LDD %stack.0, 0\n  bb.2:\n    STD $r3, %stack.1, 0\n')
assert 'STD $r1' in b
c=apply('  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = MOV_rr %stack.0\n    STD $r3, %stack.1, 0\n')
assert 'STD $r1' in c
d=apply('  bb.0:\n    STD $r1, %stack.0, 0\n    STW32 $w2, %stack.0, 0\n    $r3 = LDD %stack.0, 0\n    STD $r4, %stack.1, 0\n')
assert 'STD $r1' in d and 'STW32 $w2' in d
assert 'body:             |\n  bb.0:' in a
Path('/workspaces/kprog-raw/copyhelper57/unit-check.json').write_text(json.dumps(dict(checks=5,status='passed')))
print('private-store checks: 5 passed')
