import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe72/kprog')
from verifier_shaping import rematerialize_frame_values
head="stack:\n"+"".join("  - { id: %d, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\n"%i for i in (0,1))+"body:             |\n"
body="""  bb.0:
    successors: %bb.1
    STD $r4, %stack.0, 0
    $r2 = LDD %stack.0, 0
    $r2 = ADD_ri $r2, 8
    STD $r2, %stack.1, 0
  bb.1:
    $r3 = LDD %stack.1, 0
"""
cases=[('unchanged-root',body,True),('root-overwrite',body.replace('  bb.1:', '  bb.1:\n    STD $r5, %stack.0, 0'),False),('address-observed',body+'    $r6 = MOV_rr %stack.0\n',False),('entry-path-without-snapshot',body.replace('successors: %bb.1','successors: %bb.1, %bb.2').replace('  bb.1:', '  bb.2:\n    successors: %bb.1\n  bb.1:').replace('    STD $r2, %stack.1, 0\n',''),False)]
rows=[]
for name,source,expected in cases:
 out,changes=rematerialize_frame_values(head+source)
 assert bool(changes)==expected,(name,changes)
 if expected:
  assert '%stack.1' not in out
  assert '$r3 = LDD %stack.0, 0' in out and '$r3 = ADD_ri killed $r3, 8' in out
 rows.append(dict(case=name,passed=True))
print(json.dumps(dict(checks=len(rows),results=rows)))
