import sys,re,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist10/kprog')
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


for name,body,expected in [
 ('global address', '$r1 = LD_imm64 @arena\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0',1),
 ('address with offset', '$r1 = LD_imm64 @arena\n    $r1 = ADD_ri killed $r1, 296\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0',1),
 ('call clobber', '$r1 = LD_imm64 @arena\n    JAL 113, implicit-def dead $r1\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0',0),
 ('subregister clobber', '$r1 = LD_imm64 @arena\n    $w1 = MOV_ri_32 2\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0',0),
 ('volatile write', '$r1 = LD_imm64 @arena\n    STD $r1, %stack.0, 0 :: (volatile store (s64))\n    $r2 = LDD %stack.0, 0',0),
 ('volatile read', '$r1 = LD_imm64 @arena\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0 :: (volatile load (s64))',0),
]:
 out,r=pack_frame_webs(doc('  bb.0:\n    '+body+'\n'))
 assert r.get('rematerialized',0)==expected,(name,r)
 if expected:
  assert '%stack.0' not in out and '$r2 = LD_imm64 @arena' in out
  if name=='address with offset':assert '$r2 = ADD_ri $r2, 296' in out
 cases.append(dict(case=name,rematerialized=expected))
for same in [False,True]:
 body='  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n    $r1 = LD_imm64 @arena\n    STD $r1, %stack.0, 0\n  bb.2:\n    successors: %bb.3\n    $r1 = LD_imm64 @'+('arena' if same else 'other')+'\n    STD $r1, %stack.0, 0\n  bb.3:\n    $r2 = LDD %stack.0, 0\n'
 out,r=pack_frame_webs(doc(body))
 assert r.get('rematerialized',0)==int(same),(same,r)
 cases.append(dict(case='join '+str(same),rematerialized=int(same)))
print(json.dumps(dict(passed=len(cases),cases=cases)))

from frame_webs import frame_address_recipes
for name, instruction, expected in [
 ('signed immediate', '$r1 = MOV_ri -7', 1),
 ('wide immediate', '$r1 = LD_imm64 4294967296', 1),
 ('unknown expression', '$r1 = XOR_rr $r2, $r3', 0),
 ('immediate clobber', '$r1 = MOV_ri 5\n    $w1 = MOV_ri_32 2', 0),
]:
 out,r=pack_frame_webs(doc('  bb.0:\n    '+instruction+'\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n'))
 assert r.get('rematerialized',0)==expected,(name,r)
 if expected:assert instruction.replace('$r1','$r2') in out
 cases.append(dict(case=name,rematerialized=r.get('rematerialized',0)))
print(json.dumps(dict(extra_cases=cases[-4:]),sort_keys=True))

for other, expected in [(-7,1), (9,0)]:
 body='  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n    $r1 = MOV_ri -7\n    STD $r1, %stack.0, 0\n  bb.2:\n    successors: %bb.3\n    $r1 = MOV_ri '+str(other)+'\n    STD $r1, %stack.0, 0\n  bb.3:\n    $r2 = LDD %stack.0, 0\n'
 out,r=pack_frame_webs(doc(body));assert r.get('rematerialized',0)==expected,(other,r)
print('22 focused checks passed')
