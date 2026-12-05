import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper62/kprog');import verifier_shaping as v
head='stack:\n'+''.join(f"  - {{ id: {s}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }}\n" for s in [0,1])
body='''body:             |
  bb.0:
    successors: %bb.1
    STD $r0, %stack.0, 0
    $r9 = LDD %stack.0, 0
    $r9 = ADD_ri killed $r9, 96
    STD $r9, %stack.1, 0
    JMP %bb.1
  bb.1:
    $r8 = LDD %stack.1, 0
...
'''
s=head+body
cases={'affine':(s,True),'mutable_base':(s.replace('  bb.1:\n','  bb.1:\n    STD $r0, %stack.0, 0\n'),False),'alias':(s.replace('  bb.1:\n','  bb.1:\n    $r0 = MOV_rr %stack.0\n'),False),'width':(s.replace('ADD_ri killed $r9, 96','ADD_ri_32 killed $r9, 96'),False),'bypass_save':(s.replace('successors: %bb.1','successors: %bb.1, %bb.2').replace('  bb.1:', '  bb.2:\n    successors: %bb.1\n    $r7 = LDD %stack.1, 0\n    JMP %bb.1\n  bb.1:'),True)}
# A real alternate entry bypasses the save block.
cases['alternate_entry']=(s.replace('body:             |\n','body:             |\n  bb.2:\n    successors: %bb.0, %bb.1\n    JEQ_ri $r0, 0, %bb.1\n    JMP %bb.0\n'),False)
cases['base_defined_after_snapshot_load']=(s.replace('    STD $r0, %stack.0, 0\n','').replace('    STD $r9, %stack.1, 0','    STD $r0, %stack.0, 0\n    STD $r9, %stack.1, 0'),False)
cases['source_redefinition_cycle']=(s.replace('  bb.1:\n','  bb.1:\n    successors: %bb.0\n').replace('...','    JMP %bb.0\n...'),False)
cases['fixed_symbol']=(s.replace('$r9 = LDD %stack.0, 0','$r9 = LD_imm64 @__x86_sim_stack_arena'),True)
rows=[]
for name,(doc,want) in cases.items():
 out,changes=v.reconstruct_affine_spill(doc);got=bool(changes);assert got==want,(name,changes);rows.append(dict(case=name,changed=got,pass_=True))
Path('/workspaces/kprog-raw/copyhelper62/guards.json').write_text(json.dumps(rows,indent=2));print('affine guards',len(rows),'passed')
