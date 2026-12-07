import sys,json,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe174/kprog')
import verifier_shaping as v
head="""--- |
---
name: test
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8, }
body:             |
"""
def case(body, expected):
 out,records=v.eliminate_redundant_private_zero_stores(head+body+'...\n')
 assert len(records)==expected, (records,expected)
 return out
base="""  bb.0:
    successors: %bb.1, %bb.2
    STD_imm 0, %stack.0, 0
    JEQ_ri $r1, 0, %bb.1
    JMP %bb.2
  bb.1:
    successors: %bb.3
    STD_imm 0, %stack.0, 0
    JMP %bb.3
  bb.2:
    successors: %bb.3
    STD_imm 0, %stack.0, 0
    JMP %bb.3
  bb.3:
    successors:
    STD_imm 0, %stack.0, 0
    $r0 = LDD %stack.0, 0
    RET implicit $r0
"""
case(base,3)
case(base.replace('  bb.2:\n    successors: %bb.3\n    STD_imm 0','  bb.2:\n    successors: %bb.3\n    STD_imm 9'),1)
case(base.replace('  bb.2:\n    successors: %bb.3\n    STD_imm 0, %stack.0, 0','  bb.2:\n    successors: %bb.3\n    STB32 $w2, %stack.0, 7'),1)
case(base.replace('    JEQ_ri','    $r5 = MOV_rr %stack.0\n    JEQ_ri'),0)
loop="""  bb.0:
    successors: %bb.1
    JMP %bb.1
  bb.1:
    successors: %bb.1, %bb.2
    STD_imm 0, %stack.0, 0
    JNE_ri $r1, 0, %bb.1
    JMP %bb.2
  bb.2:
    successors:
    STD_imm 0, %stack.0, 0
    RET implicit $r0
"""
case(loop,1)
# The first clear remains even when a loop backedge is known zero.
assert 'STD_imm 0' in case(loop,1).split('bb.1:')[1].split('bb.2:')[0]
(Path('/workspaces/kprog-raw/xframe174')/'tests.json').write_text(json.dumps({'status':'passed','checks':['all-path zero join','nonzero predecessor','partial-byte predecessor','addressed spill exclusion','loop entry unknown','backedge fixed point']},indent=2)+'\n')
print('passed 6 must-zero CFG cases')

def execute(mir, initial, branch, byte):
 blocks=v.machine_blocks(mir.split('body:             |',1)[1])
 cell=bytearray(initial.to_bytes(8,'little'));n=0
 for _ in range(20):
  for line in blocks[n]['lines']:
   m=re.search(r'STD_imm (\d+), %stack.0, 0',line)
   if m:cell[:]=int(m[1]).to_bytes(8,'little')
   if 'STB32' in line:cell[7]=byte
   m=re.search(r'JEQ_ri \$r1, 0, %bb.(\d+)',line)
   if m and branch==0:n=int(m[1]);break
   m=re.search(r'JMP %bb.(\d+)',line)
   if m:n=int(m[1]);break
   if line.strip().startswith('RET'):return int.from_bytes(cell,'little')
  else:raise AssertionError('no exit')
 raise AssertionError('step bound')
cases=0
for body in [base,base.replace('  bb.2:\n    successors: %bb.3\n    STD_imm 0','  bb.2:\n    successors: %bb.3\n    STD_imm 9'),base.replace('  bb.2:\n    successors: %bb.3\n    STD_imm 0, %stack.0, 0','  bb.2:\n    successors: %bb.3\n    STB32 $w2, %stack.0, 7')]:
 original=head+body+'...\n';new,_=v.eliminate_redundant_private_zero_stores(original)
 for initial in [0,1,255,2**64-1]:
  for branch in [0,1]:
   for byte in [0,1,255]:
    assert execute(original,initial,branch,byte)==execute(new,initial,branch,byte)
    cases+=1
p=Path('/workspaces/kprog-raw/xframe174/tests.json');data=json.loads(p.read_text());data['equivalent_outcomes']=cases;p.write_text(json.dumps(data,indent=2)+'\n')
print('passed',cases,'interpreted original/transformed outcomes')
