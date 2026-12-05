import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe28/kprog');import verifier_shaping as v
head='stack:\n'+''.join(f"  - {{ id: {i}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }}\n" for i in range(3))+'body:             |\n'
cases=[('partial-copy','''  bb.0:
    $r1 = LDD %stack.0, 0
    STD killed $r1, %stack.1, 0
    $w2 = LDW32 %stack.1, 0
''','LDW32 %stack.0',True),('partial-clobber','''  bb.0:
    $r1 = LDD %stack.0, 0
    STD killed $r1, %stack.1, 0
    STW_imm 9, %stack.0, 0
    $w2 = LDW32 %stack.1, 0
''','LDW32 %stack.1',False),('wide-after-partial','''  bb.0:
    $w1 = LDW32 %stack.0, 0
    STW32 killed $w1, %stack.1, 0
    $r2 = LDD %stack.1, 0
''','LDD %stack.1',False),('constant-partial','''  bb.0:
    $w1 = MOV_ri_32 7
    STW32 killed $w1, %stack.1, 0
    $w2 = LDW32 %stack.1, 0
''','$w2 = MOV_ri_32 7',True),('volatile','''  bb.0:
    $r1 = LDD %stack.0, 0 :: (volatile load (s64))
    STD killed $r1, %stack.1, 0
    $r2 = LDD %stack.1, 0
''','LDD %stack.1',False),('join-register','''  bb.0:
    successors: %bb.1, %bb.2
    $r1 = LDD %stack.0, 0
    JEQ_ri $r2, 0, %bb.2
  bb.1:
    successors: %bb.3
    JMP %bb.3
  bb.2:
    successors: %bb.3
    JMP %bb.3
  bb.3:
    STD killed $r1, %stack.1, 0
    $r2 = LDD %stack.1, 0
''','LDD %stack.0',True),('join-mismatch','''  bb.0:
    successors: %bb.1, %bb.2
    $r1 = LDD %stack.0, 0
    JEQ_ri $r2, 0, %bb.2
  bb.1:
    successors: %bb.3
    $r1 = MOV_ri 4
    JMP %bb.3
  bb.2:
    successors: %bb.3
    JMP %bb.3
  bb.3:
    STD killed $r1, %stack.1, 0
    $r2 = LDD %stack.1, 0
''','LDD %stack.1',False)]
rows=[]
for name,body,expected,changed in cases:
 out,rec=v.recompute_frame_values(head+body)
 assert expected in out and bool(rec)==changed,(name,rec,out)
 rows.append(dict(case=name,passed=True,changes=rec))
Path('/workspaces/kprog-raw/atetframe28/checks.json').write_text(json.dumps(rows,indent=2)+'\n');print('focused cases',len(rows),'passed')
