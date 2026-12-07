import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe178/kprog')
import verifier_shaping as v
r=Path('/workspaces/kprog-raw/xframe178')
head='--- |\n---\nname: test\nstack:\n  - { id: 0, name: "", type: spill-slot, offset: 0, size: 8, alignment: 8, }\nbody:             |\n'
store='    $w1 = MOV_rr_32 $w2\n    STD $r1, %stack.0, 0\n'
load='    $r3 = LDD %stack.0, 0\n'
address=load+'    $r4 = nuw nsw ADD_ri killed $r3, 144\n'
cases=[
 ('reuse after address','  bb.0:\n'+store+address+store+load,1,1),
 ('reuse before address','  bb.0:\n'+store+load+store+address,1,1),
 ('both reaching definitions','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n'+store+'  bb.2:\n    successors: %bb.3\n'+store+'  bb.3:\n'+address,0,0),
 ('dominating last definition','  bb.0:\n    successors: %bb.1\n'+store+'  bb.1:\n'+store+address,1,0),
 ('loop reaching definition','  bb.0:\n    successors: %bb.1\n'+store+'  bb.1:\n    successors: %bb.1\n'+address+store,0,0),
 ('unrelated branch','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n'+store+address+'  bb.2:\n'+store+load,1,1),
]
for name,body,stores,loads in cases:
 output,records=v.split_zero_extended_private_stores(head+body)
 got=(sum(x.get('split_u32_store',False) for x in records),sum(x.get('u32_reload',False) for x in records))
 assert got==(stores,loads),(name,got,(stores,loads))
(r/'lifetime-tests.json').write_text(json.dumps({'status':'passed','cases':[x[0] for x in cases]},indent=2)+'\n')
print('lifetime cases:',len(cases),'passed')
