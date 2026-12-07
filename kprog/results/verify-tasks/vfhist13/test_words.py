import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist13/kprog')
from frame_webs import pack_frame_webs

def doc(body):
 return "stack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 4, alignment: 4,\n       stack-id: default }\nbody:             |\n"+body
cases=[]
for name,body,expected in [
 ('constant', '    $w1 = MOV_ri_32 6\n    STW32 $w1, %stack.0, 0\n    $w2 = LDW32 %stack.0, 0',1),
 ('copy','    $w1 = MOV_ri_32 6\n    $w3 = MOV_rr_32 $w1\n    STW32 $w3, %stack.0, 0\n    $w2 = LDW32 %stack.0, 0',1),
 ('clobber','    $w1 = MOV_ri_32 6\n    $r1 = LDD $r2, 0\n    STW32 $w1, %stack.0, 0\n    $w2 = LDW32 %stack.0, 0',0),
 ('volatile','    $w1 = MOV_ri_32 6\n    STW32 $w1, %stack.0, 0 :: (volatile store (s32))\n    $w2 = LDW32 %stack.0, 0',0),
 ('mixed-width','    $w1 = MOV_ri_32 6\n    STW32 $w1, %stack.0, 0\n    $w2 = LDH32 %stack.0, 0',0),
]:
 out,r=pack_frame_webs(doc('  bb.0:\n'+body+'\n'))
 assert r.get('rematerialized',0)==expected,(name,r)
 if expected: assert '$w2 = MOV_ri_32 6' in out,out
 cases.append(dict(case=name,rematerialized=expected))
print(json.dumps(cases))
