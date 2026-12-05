import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[4]))
import verifier_shaping as v
head="""---
name: test
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
"""
identity='INLINEASM &"$0 = $0", 1 /* sideeffect attdialect */, 65546 /* regdef:GPR32 */, def $w1, 2147483657 /* reguse tiedto:$0 */, $w1(tied-def 3), !1, implicit killed $r1, implicit-def $r1, debug-location !2'
def block(n,targets,instructions):
 return '  bb.'+str(n)+':\n'+('    successors: '+', '.join('%bb.'+str(t) for t in targets)+'\n' if targets else '')+'\n'.join('    '+i for i in instructions)+'\n'
wide=['$r1 = LD_imm64 4294967296','STD $r1, %stack.0, 0']
small=['$w1 = MOV_ri_32 7',identity,'STD $r1, %stack.0, 0']
read=['$r2 = LDD %stack.0, 0']
doc=head+block(0,[1],wide+read+['JMP %bb.1'])+block(1,[],small+read+['RET'])+'...\n'

def fixture(bypass=False):
 return head+block(0,[1,2],['JEQ_ri $r0, 0, %bb.2','JMP %bb.1'])+block(1,[3,4] if bypass else [3],small+(['JEQ_ri $r0, 0, %bb.4'] if bypass else [])+['JMP %bb.3'])+block(2,[4],wide+['JMP %bb.4'])+block(3,[4],read+['JMP %bb.4'])+block(4,[],read+['RET'])+'...\n'
out,changes=v.narrow_scalar_regions(fixture())
assert any('split_exit' in x for x in changes), changes
bs=v.machine_blocks(out.split('body:             |',1)[1])
assert any('LDW32' in l for l in bs[3]['lines'])
assert any('STD $r2, %stack.0, 0' in l for l in bs[3]['lines'])
assert any('LDD %stack.0, 0' in l for l in bs[4]['lines'])
assert not v.narrow_scalar_regions(fixture(True))[1]
print('4 exit-boundary cases passed')
