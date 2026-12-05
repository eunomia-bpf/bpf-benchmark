import sys,json,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper69/kprog')
from verifier_shaping import reuse_frame_storage
decl=lambda n,k,z:f"  - {{ id: {n}, name: '', type: {k}, offset: 0, size: {z}, alignment: 8,\n      stack-id: default }}\n"
head='stack:\n'+decl(0,'default',8)+decl(1,'spill-slot',8)+decl(20,'default',16)
ops="""    STD_imm 0, %stack.0, 0
    $r1 = MOV_rr %stack.0
    $r2 = MOV_ri 8
    JAL 113, implicit $r1, implicit $r2
    STB32 $w3, %stack.0, 0
    $r3 = LDD %stack.0, 0
"""
def doc(first=ops,second=ops):
 return head+'body:             |\n  bb.0:\n    successors: %bb.1\n    STD $r6, %stack.1, 0\n'+first+'    JMP %bb.1\n  bb.1:\n'+second+'    $r6 = LDD %stack.1, 0\n    RET\n'
rows=[]
for name,document,split in [
 ('partial_write_local',doc(),True),
 ('escaped_address',doc(ops.replace('    $r2 = MOV_ri 8','    $r6 = COPY $r1\n    $r2 = MOV_ri 8')),False),
 ('unknown_width',doc(ops.replace('$r2 = MOV_ri 8','$r2 = COPY $r7')),False),
 ('live_successor',doc(second='    $r7 = LDD %stack.0, 0\n'+ops),False),
]:
 out,changes=reuse_frame_storage(document);parts=[c for c in changes if 'block' in c]
 assert bool(parts)==split,(name,changes)
 assert out.count('STB32')==document.count('STB32'),name
 assert all(c['storage']>20 for c in parts),(name,parts)
 rows.append(dict(case=name,passed=True,splits=len(parts)))
Path('/workspaces/kprog-raw/copyhelper73/guard-cases.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(rows))
