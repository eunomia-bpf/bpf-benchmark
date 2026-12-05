import sys,re,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-asubptr3/kprog')
from verifier_shaping import reuse_frame_storage
head='stack:\n'+''.join('  - { id: %d, name: "", type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, callee-saved-register: "", callee-saved-restored: true,\n      debug-info-variable: "", debug-info-expression: "", debug-info-location: "" }\n'%i for i in range(3))
body='''body:             |
  bb.0:
    successors: %bb.1
    STD $r1, %stack.0, 0
  bb.1:
    successors: %bb.2
    $r2 = LDD %stack.0, 0
    $r3 = COPY $r2
    $r3 = ADD_ri killed $r3, 24
    STD $r3, %stack.1, 0
  bb.2:
    $r4 = LDD %stack.1, 0
    $r5 = LDD %stack.2, 0
'''
cases={'unchanged-base':(body,True),
 'base-written-after-entry':(body.replace('  bb.2:\n','  bb.2:\n    STD $r6, %stack.0, 0\n'),False),
 'partial-read':(body.replace('$r4 = LDD','$w4 = LDW32'),False),
 'read-before-definition':(body.replace('    STD $r3, %stack.1, 0','    $r4 = LDD %stack.1, 0\n    STD $r3, %stack.1, 0'),False),
 'call-clobber':(body.replace('    STD $r3, %stack.1, 0','    JAL 1, implicit-def $r3\n    STD $r3, %stack.1, 0'),False),
 'variable-offset':(body.replace('ADD_ri killed $r3, 24','ADD_rr killed $r3, $r7'),False),
 'base-address-taken':(body.replace('    $r2 = LDD','    $r7 = MOV_rr %stack.0\n    $r2 = LDD'),False)}
records=[]
for name,(b,expected) in cases.items():
 out,changes=reuse_frame_storage(head+b);rebuilt=[c for c in changes if 'base' in c]
 assert bool(rebuilt)==expected,(name,changes)
 if expected:
  assert '%stack.1' not in out
  assert '$r4 = LDD %stack.0, 0\n    $r4 = ADD_ri killed $r4, 24' in out
 records.append(dict(case=name,passed=True,rematerialized=rebuilt))
print(json.dumps(records))
