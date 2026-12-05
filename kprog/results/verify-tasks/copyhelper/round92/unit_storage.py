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

# A pre-packing reuse must retain four-byte cells for pairing.
def decl(slot,size):
 return head.split('body:             |')[0].split('stack:\n')[1].replace('id: 0,','id: '+str(slot)+',').replace('size: 8,','size: '+str(size)+',')
h='---\nname: test\nstack:\n'+decl(0,8)+decl(1,4)+decl(2,4)+'body:             |\n'
body=block(0,[],['$r1 = LD_imm64 4294967296','STD $r1, %stack.0, 0','$r2 = LDD %stack.0, 0','STW32 $w1, %stack.1, 0','$w2 = LDW32 %stack.1, 0','STW32 $w1, %stack.2, 0','$w2 = LDW32 %stack.2, 0','RET'])+'...\n'
out,changes=v.reuse_frame_storage(h+body,preserve_widths=True)
assert all(x['slot']!=0 and x['storage']!=0 for x in changes), changes
assert any(x['slot']==2 and x['storage']==1 for x in changes),changes
_,mixed=v.reuse_frame_storage(h+body)
assert any(x['storage']==0 for x in mixed),mixed
# Overlapping four-byte values must retain distinct cells.
body=block(0,[],['STW32 $w1, %stack.1, 0','STW32 $w2, %stack.2, 0','$w3 = LDW32 %stack.1, 0','$w4 = LDW32 %stack.2, 0','RET'])+'...\n'
assert not v.reuse_frame_storage(h+body,preserve_widths=True)[1]
print('4 storage-color cases passed')
