from pathlib import Path
import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe24/kprog')
from verifier_shaping import recompute_frame_values
head='stack:\n'+''.join(f"  - {{ id: {i}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }}\n" for i in range(3))+'body:             |\n'
base='''  bb.0:
    $r1 = LDD %stack.0, 0
    $r1 = ADD_ri killed $r1, 240
    STD killed $r1, %stack.1, 0
'''
cases=[('affine',base+'    $r2 = LDD %stack.1, 0\n',True),('root-write',base+'    STD_imm 9, %stack.0, 0\n    $r2 = LDD %stack.1, 0\n',False),('indirect-root',base+'    $r3 = MOV_rr %stack.0\n    $r2 = LDD %stack.1, 0\n',False),('call',base+'    JAL -1, implicit-def $r1\n    $r2 = LDD %stack.1, 0\n',True),('root-write-branch',base+'    successors: %bb.1, %bb.2\n    JEQ_ri $r0, 0, %bb.1\n    JMP %bb.2\n  bb.1:\n    successors: %bb.2\n    STD_imm 9, %stack.0, 0\n    JMP %bb.2\n  bb.2:\n    $r2 = LDD %stack.1, 0\n',False)]
rows=[]
for name,body,want in cases:
 out,rec=recompute_frame_values(head+body)
 assert bool(rec)==want,(name,rec)
 if want:assert '$r2 = ADD_ri killed $r2, 240' in out and '%stack.1' not in out,(name,out)
 rows.append(dict(case=name,passed=True,changes=rec))
Path('/workspaces/kprog-raw/atetframe24/unit-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
print('focused checks',len(rows),'passed')
