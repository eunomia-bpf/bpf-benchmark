from pathlib import Path
import json,sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe85/kprog')
from verifier_shaping import rematerialize_fixed_frame_values
head="""---
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
"""
def joined(left,right,entry='',tail=''):
 return f'''  bb.0:
    successors: %bb.1, %bb.2
{entry}  bb.1:
    successors: %bb.3
{left}  bb.2:
    successors: %bb.3
{right}  bb.3:
    $r2 = LDD %stack.0, 0
{tail}    RET $r2
'''
def define(value='7',add=''):
 return f'    $r1 = MOV_ri {value}\n'+add+'    STD $r1, %stack.0, 0\n'
cases=[('identical_join',joined(define(),define()),True),
 ('different_join',joined(define(),define('9')),False),
 ('missing_join',joined(define(),''),False),
 ('early_read',joined(define(),define(),'    $r3 = LDD %stack.0, 0\n'),False),
 ('same_offsets',joined(define(add='    $r1 = ADD_ri $r1, 3\n'),define(add='    $r1 = ADD_ri $r1, 3\n')),True),
 ('different_offsets',joined(define(),define(add='    $r1 = ADD_ri $r1, 3\n')),False),
 ('unknown_definition',joined(define(),'    STD $r1, %stack.0, 0\n'),False),
 ('same_address',joined(define('@global').replace('MOV_ri','LD_imm64'),define('@global').replace('MOV_ri','LD_imm64')),True),
 ('different_address',joined(define('@global').replace('MOV_ri','LD_imm64'),define('@other').replace('MOV_ri','LD_imm64')),False),
 ('single_store','  bb.0:\n'+define()+'    $r2 = LDD %stack.0, 0\n    RET $r2\n',True),
 ('volatile',joined(define(),define()).replace('STD $r1, %stack.0, 0','STD $r1, %stack.0, 0 :: (volatile store (s64))',1),False)]
rows=[]
cases += [('default_'+name,body,expected) for name,body,expected in cases]
for name,body,expected in cases:
 head0=head.replace('type: spill-slot','type: default') if name.startswith('default_') else head
 result,changes=rematerialize_fixed_frame_values(head0+body)
 assert bool(changes)==expected,(name,changes)
 if expected:assert '%stack.0' not in result
 else:assert result==head0+body or '%stack.0' in result
 rows.append(dict(case=name,transformed=bool(changes),passed=True))
Path('/workspaces/kprog-raw/xlsframe85/unit-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows),'rematerialization checks passed')
