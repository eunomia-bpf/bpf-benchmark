import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe56/kprog')
from verifier_shaping import rematerialize_fixed_spill_addresses
head="stack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\n"
body="""  bb.0:
    successors: %bb.1
    $r2 = LD_imm64 @arena
    $r2 = ADD_ri killed $r2, 360
    STD $r2, %stack.0, 0
  bb.1:
    $r3 = LDD %stack.0, 0
    RET $r3
"""
cases={
'fixed_global':(body,1),
'volatile':(body.replace('LD_imm64 @arena','LDD $r1, 0 :: (volatile load (s64))'),0),
'two_definitions':(body.replace('  bb.1:', '    STD $r2, %stack.0, 0\n  bb.1:'),0),
'partial_read':(body.replace('LDD %stack.0','LDW32 %stack.0'),0),
'call_clobber':(body.replace('    STD','    JAL 7\n    STD'),0),
'entry_read_first':(body.replace('    STD','    $r3 = LDD %stack.0, 0\n    STD'),0),
'unknown_opcode':(body.replace('ADD_ri','ADD_rr'),0),
'address_escape':(body.replace('    RET','    $r4 = MOV_rr %stack.0\n    RET'),0)
}
result=[]
for name,(b,n) in cases.items():
 out,changes=rematerialize_fixed_spill_addresses(head+'body:             |\n'+b)
 assert len(changes)==n,(name,changes)
 if n:
  assert '$r3 = LD_imm64 @arena\n    $r3 = ADD_ri $r3, 360' in out
  assert '%stack.0' not in out
 result.append(dict(case=name,changed_slots=len(changes),passed=True))
Path('/workspaces/kprog-raw/xframe56/unit-results.json').write_text(json.dumps(result,indent=2))
print('unit cases',len(result),'passed')
