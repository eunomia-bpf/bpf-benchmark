import sys
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper94/kprog')
import verifier_shaping as v
def decl(i):
 return "  - { id: %d, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\n"%i
head='---\nname: test\nstack:\n'+decl(361)+decl(3610)
body='body:             |\n  bb.0:\n    $r1 = LDD %stack.3610, 0\n    RET\n...\n'
out,removed=v.remove_unused_frame_storage(head+body)
assert removed==[361] and 'id: 3610,' in out and 'id: 361,' not in out
assert v.remove_unused_frame_storage(out)==(out,[])
assert not v.remove_unused_frame_storage(head+body.replace('RET','$r2 = MOV_rr %stack.361\n    RET'))[1]
assert not v.remove_unused_frame_storage(head+body.replace('RET','$r2 = LDD %stack.361, 0\n    RET'))[1]
assert not v.remove_unused_frame_storage(head.replace('name: test',"name: test\nstackProtector: '%stack.361'")+body)[1]
print('5 unused-frame cases passed')
