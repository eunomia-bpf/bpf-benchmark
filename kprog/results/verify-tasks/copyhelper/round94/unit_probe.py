import sys,inspect,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper94/kprog')
import verifier_shaping as v
if '--candidate' in sys.argv:
 source=inspect.getsource(v.reuse_frame_storage).replace("indirect[number, i] = (slot, helper == '@bpf_iter_num_new')", "indirect[number, i] = (slot, helper == '@bpf_iter_num_new' or helper == '113' and width == 8)")
 exec(source,v.__dict__)
def decl(i):
 return "  - { id: %d, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\n"%i
head='---\nname: test\nstack:\n'+decl(0)+decl(1)+'body:             |\n'
def run(lines):
 document=head+'  bb.0:\n'+'\n'.join('    '+x for x in lines)+'\n...\n'
 return v.reuse_frame_storage(document)[1]
call=lambda n:['$r1 = MOV_rr %stack.1','$r2 = MOV_ri '+str(n),'JAL 113, implicit $r1, implicit $r2, implicit $r3, implicit-def $r0']
before=['STD $r6, %stack.0, 0','$r7 = LDD %stack.0, 0']
after=['$r8 = LDD %stack.1, 0','RET']
changes=run(before+call(8)+after)
assert any(c['slot']==1 and c['storage']==0 for c in changes),changes
assert not run(before+call(4)+after)
assert not run(['STD $r6, %stack.0, 0']+call(8)+['$r7 = LDD %stack.0, 0']+after)
assert not run(['STD $r6, %stack.0, 0']+call(8)[:2]+['$r7 = LDD %stack.0, 0']+call(8)[2:]+after)
assert not run(['STD $r8, %stack.1, 0']+before+call(4)+after)
print('5 helper-output lifetime cases passed')
