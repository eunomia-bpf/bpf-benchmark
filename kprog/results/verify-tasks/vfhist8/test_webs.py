import sys,re,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist8/kprog')
from frame_webs import pack_frame_webs

def doc(body,size=8):
 return 'stack:\n  - { id: 0, name: \'\', type: spill-slot, offset: 0, size: '+str(size)+', alignment: '+str(size)+',\n       stack-id: default }\nbody:             |\n'+body
cases=[]
def check(name,body,expected,size=8):
 out,r=pack_frame_webs(doc(body,size));actual=r.get('web_count',0)
 assert actual==expected,(name,actual,expected)
 cases.append(dict(case=name,webs=actual,extent=r.get('extent')))
check('independent full definitions','  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    STD $r3, %stack.0, 0\n    $r4 = LDD %stack.0, 0\n',2)
check('branch definitions join','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n    STD $r1, %stack.0, 0\n  bb.2:\n    successors: %bb.3\n    STD $r2, %stack.0, 0\n  bb.3:\n    $r3 = LDD %stack.0, 0\n',1)
check('partial overwrite retains upper bytes','  bb.0:\n    STD $r1, %stack.0, 0\n    STW32 $w2, %stack.0, 0\n    $r3 = LDD %stack.0, 0\n',1)
check('partial overwrite with independent low read','  bb.0:\n    STD $r1, %stack.0, 0\n    STW32 $w2, %stack.0, 0\n    $w3 = LDW32 %stack.0, 0\n',2)
check('undefined predecessor retained','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.2\n    STD $r1, %stack.0, 0\n  bb.2:\n    $r3 = LDD %stack.0, 0\n',0)
check('address taken retained','  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = MOV_rr %stack.0\n    $r3 = LDD %stack.0, 0\n',0)
check('private volatile bytes','  bb.0:\n    STB32 $w1, %stack.0, 0 :: (volatile store (s8))\n    $w2 = LDB32 %stack.0, 0 :: (volatile load (s8))\n',1,1)
# Physical placement must keep simultaneous cells separate and may reuse
# cells once their independent values are dead.
d = doc("  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    STD $r3, %stack.1, 0\n    $r4 = LDD %stack.1, 0\n")
d = d.replace('body:             |', "  - { id: 1, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n       stack-id: default }\nbody:             |")
out,r=pack_frame_webs(d)
assert r['extent']==8 and not r.get('unchanged')
accesses=re.findall(r'%stack\.(\d+), (\d+)',out.split('body:             |')[1])
assert len(set(accesses))==1
cases.append(dict(case='physical reuse of disjoint values',extent=r['extent']))
print(json.dumps(cases))
