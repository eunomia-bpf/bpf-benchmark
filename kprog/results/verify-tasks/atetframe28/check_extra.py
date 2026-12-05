import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe28/kprog')
import verifier_shaping as v
head='stack:\n'+''.join(f"  - {{ id: {i}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }}\n" for i in range(3))+'body:             |\n'
seed="    $r4 = LDD %stack.0, 0\n    STD $r4, %stack.2, 0\n    $r5 = LDD %stack.2, 0\n"
cases=[('store-root',"    STD $r1, %stack.0, 0\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n",'%stack.1',False),('partial-overwrite',seed+"    STW_imm 1, %stack.1, 0\n    STW_imm 2, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n",'STW_imm 1',False),('upper-bytes-live',seed+"    STD $r1, %stack.1, 0\n    STW_imm 2, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n",'STD $r1, %stack.1',True)]
rows=[]
for name,body,needle,present in cases:
 out,rec=v.recompute_frame_values(head+'  bb.0:\n'+body)
 assert (needle in out)==present,(name,out)
 rows.append(dict(case=name,passed=True,changes=rec))
Path('/workspaces/kprog-raw/atetframe28/extra-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
print('additional focused cases',len(rows),'passed')
