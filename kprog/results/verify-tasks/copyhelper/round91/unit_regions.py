import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper91/kprog')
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
out,changes=v.narrow_scalar_regions(doc)
assert len(changes)==1 and '$r2 = LDD %stack.0, 0' in out and '$w2 = LDW32 %stack.1, 0' in out
assert 'STW32 $w1, %stack.1, 0' in out
for other in [wide,[]]:
 doc=head+block(0,[1,2],['JEQ_ri $r0, 0, %bb.2','JMP %bb.1'])+block(1,[3],small+['JMP %bb.3'])+block(2,[3],other+['JMP %bb.3'])+block(3,[],read+['RET'])+'...\n'
 assert v.narrow_scalar_regions(doc)[1]==[]
assert v.local_u32_stores('  bb.0:\n    '+identity+'\n    STD $r1, %stack.0, 0\n')=={0}
assert v.local_u32_stores('  bb.0:\n    '+identity.replace('$0 = $0','$0 += $0')+'\n    STD $r1, %stack.0, 0\n')==set()
Path('/workspaces/kprog-raw/copyhelper91/unit-results.json').write_text(json.dumps(dict(cases=5,status='passed'))+'\n')
print('5 scalar-region cases passed')
