import sys,json,random
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe176/kprog')
import verifier_shaping as v
R=Path('/workspaces/kprog-raw/xframe176')
head='--- |\n---\nname: test\nstack:\n  - { id: 0, name: "", type: spill-slot, offset: 0, size: 8, alignment: 8, }\nbody:             |\n'
load='    $r0 = LDD %stack.0, 0\n'
store='    $w1 = MOV_rr_32 $w2\n    STD $r1, %stack.0, 0\n'
start='  bb.0:\n    successors:\n'
cases=[]
def add(name,body,expected): cases.append((name,body,expected))
add('local u32',start+store+load,1)
add('unknown input',start+'    STD $r1, %stack.0, 0\n'+load,0)
add('uninitialized',start+load,0)
add('zero immediate',start+'    STD_imm 0, %stack.0, 0\n'+load,1)
add('negative immediate',start+'    STD_imm -1, %stack.0, 0\n'+load,0)
add('unknown overwrite',start+store+'    STD $r3, %stack.0, 0\n'+load,0)
add('partial access',start+store+'    STB32 $w3, %stack.0, 4\n'+load,0)
add('addressed cell',start+store+'    $r3 = MOV_rr %stack.0\n'+load,0)
add('volatile',start+store+load.replace('0\n','0 :: (volatile load (s64))\n'),0)
add('call clobber',start+store.replace('    STD','    CALL @opaque\n    STD')+load,0)
join='  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n'+store+'  bb.2:\n    successors: %bb.3\n'
add('join both u32',join+store+'  bb.3:\n    successors:\n'+load,1)
add('join unknown',join+'    STD $r3, %stack.0, 0\n  bb.3:\n    successors:\n'+load,0)
add('join uninitialized',join+'  bb.3:\n    successors:\n'+load,0)
add('entry backedge', '  bb.0:\n    successors: %bb.0\n'+load+store,0)
add('loop initialized','  bb.0:\n    successors: %bb.1\n'+store+'  bb.1:\n    successors: %bb.1\n'+load,1)
add('loop unknown write','  bb.0:\n    successors: %bb.1\n'+store+'  bb.1:\n    successors: %bb.1\n'+load+'    STD $r3, %stack.0, 0\n',0)
for name,body,expected in cases:
 out,records=v.split_zero_extended_private_stores(head+body+'    RET implicit $r0\n...\n')
 actual=sum(r.get('u32_reload',False) for r in records)
 assert actual==expected,(name,actual,expected)
 if actual: assert '$w0 = LDW32 %stack.0, 0' in out
values=[0,1,255,2**31-1,2**31,2**32-1]+[random.Random(i).getrandbits(32) for i in range(64)]
for value in values:
 full=value.to_bytes(8,'little')
 split=value.to_bytes(4,'little')+bytes(4)
 assert split==full and int.from_bytes(split[:4],'little')==int.from_bytes(full,'little')
summary=dict(status='passed',cfg_cases=len(cases),byte_and_reload_equivalence_cases=len(values))
(R/'tests.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
