import sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-mirspill/kprog')
import verifier_shaping as v
head="stack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, debug-info-location: '' }\nbody:             |\n"
base='  bb.0:\n    $r1 = MOV_ri 1\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n'
cases=[('constant',base,True),('unknown',base.replace('    $r1 = MOV_ri 1\n',''),False),('call',base.replace('    STD','    JAL 5, implicit-def $r1\n    STD'),False),('partial',base.replace('    $r2 =','    STW32 $w1, %stack.0, 0\n    $r2 ='),False),('address',base+'    $r3 = FI_ri %stack.0, 0\n',False),('early_read',base.replace('    $r1 =','    $r4 = LDD %stack.0, 0\n    $r1 ='),False)]
for name,body,want in cases:
 out,removed=v.rematerialize_constant_spills(head+body)
 assert bool(removed)==want,(name,removed)
 if want:assert '%stack.0' not in out
 print(name,'passed')
join='  bb.0:\n    successors: %bb.1, %bb.2\n    $r1 = MOV_ri 1\n  bb.1:\n    successors: %bb.3\n    STD $r1, %stack.0, 0\n  bb.2:\n    successors: %bb.3\n    STD $r1, %stack.0, 0\n  bb.3:\n    $r2 = LDD %stack.0, 0\n'
assert v.rematerialize_constant_spills(head+join)[1]==[0]
assert not v.rematerialize_constant_spills(head+join.replace('  bb.2:\n','  bb.2:\n    $r1 = MOV_ri 2\n'))[1]
assert not v.rematerialize_constant_spills(head+base.replace('    $r2 =','    $w1 = MOV_ri_32 2\n    STD $r1, %stack.0, 0\n    $r2 ='))[1]
print('equal join, unequal join, register alias passed')
extra="  - { id: 1, name: '', type: default, offset: 0, size: 8, alignment: 8,\n      stack-id: default, debug-info-location: '' }\n"
h=head.replace('body:             |',extra+'body:             |')
b='  bb.0:\n    $r1 = MOV_ri 0\n    STD $r1, %stack.1, 0\n    STD_imm 1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n    STD $r2, %stack.0, 0\n    $r3 = LDD %stack.0, 0\n'
assert not v.rematerialize_constant_spills(h+b)[1]
print('ineligible-slot propagation passed')
