from pathlib import Path
import json,sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe85/kprog')
from verifier_shaping import rematerialize_frame_constants
header="""---
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
"""
rows=[]
for count,cycle,unknown in [(1500,False,False),(1500,False,True),(1500,True,False)]:
    body='  bb.0:\n    successors: %bb.1\n    $r1 = MOV_ri 7\n'
    for n in range(1,count):
        parent=1 if cycle and n==count-1 else n+1
        body+=f'  bb.{n}:\n    successors: %bb.{parent}\n'
    body+=f'  bb.{count}:\n'
    if unknown:body+='    $r1 = LDD $r3, 0\n'
    body+='    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    RET $r2\n'
    out,changes=rematerialize_frame_constants(header+body)
    reloads=[c for c in changes if c.get('kind')!='dead_store']
    assert len(reloads)==int(not cycle and not unknown),(cycle,unknown,len(reloads))
    rows.append(dict(blocks=count+1,cycle=cycle,unknown=unknown,reloads=len(reloads),passed=True))
body='  bb.0:\n    $r1 = MOV_ri 7\n'+''.join('    $r1 = ADD_ri $r1, 1\n' for _ in range(1500))+'    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    RET $r2\n'
out,changes=rematerialize_frame_constants(header+body)
assert any(c.get('kind')!='dead_store' for c in changes)
rows.append(dict(additions=1500,passed=True))
Path('/workspaces/kprog-raw/xlsframe85/deep-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows),'deep traversal checks passed')
