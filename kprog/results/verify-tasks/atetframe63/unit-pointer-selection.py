import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe63/kprog')
import verifier_shaping as v
head='--- |\n  @__a64_stack = internal global [8 x i64] zeroinitializer\n\n---\nname: trusted\nstack:\n'
for i in range(2):
 head += "  - { id: %d, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }\n" % i

def fixture(pointer=True):
 return head+"""body:             |
  bb.0:
    successors: %bb.1(0x40000000), %bb.2(0x40000000)
    liveins: $r1
    STD_imm 0, %stack.1, 0
    $r2 = MOV_ri 16
    STD $r2, %stack.0, 0
    $r3 = LDD %stack.0, 0
    JSGT_ri $r3, 15, %bb.1
    JMP %bb.2
  bb.1:
    successors: %bb.2(0x80000000)
    STD $r1, %stack.1, 0
    JMP %bb.2
  bb.2:
    $r0 = LDD %stack.1, 0
    RET implicit $r0
""".replace('    STD $r1, %stack.1, 0', '    STD $r1, %stack.1, 0' if pointer else '    STD_imm 5, %stack.1, 0')
a,rows=v.split_physical_spill_components(fixture());selector=next(r for r in rows if r['slot']==0)
assert selector['scalar'] and selector['context_tag'],rows
b,ordinary=v.split_physical_spill_components(fixture(False));selector2=next(r for r in ordinary if r['slot']==0)
assert selector2['scalar'] and not selector2['context_tag'],ordinary
print(json.dumps(dict(pointer_selection_local=selector['context_tag'],ordinary_selection_local=selector2['context_tag'],status='pass')))
