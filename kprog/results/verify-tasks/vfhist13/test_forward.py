import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist13/kprog')
from frame_webs import pack_frame_webs
head="stack:\n  - { id: 0, name: '', type: spill-slot, offset: 0, size: 4, alignment: 4,\n       stack-id: default }\nbody:             |\n"
cases=[]
for name,prefix,expected in [
 ('predecessor constant','  bb.0:\n    successors: %bb.1\n    $w1 = MOV_ri_32 6\n  bb.1:\n',1),
 ('predecessor copy','  bb.0:\n    successors: %bb.1\n    $w2 = MOV_ri_32 6\n  bb.1:\n    $w1 = COPY $w2\n',1),
 ('call clobber','  bb.0:\n    successors: %bb.1\n    $w1 = MOV_ri_32 6\n  bb.1:\n    CALL @fn, implicit-def $r1\n',0),
 ('loop constant','  bb.0:\n    successors: %bb.1\n    $w1 = MOV_ri_32 6\n  bb.1:\n    successors: %bb.1\n',1),
 ('undefined loop input','  bb.0:\n    successors: %bb.1\n  bb.1:\n    successors: %bb.1\n',0),
 ('register view clobber','  bb.0:\n    successors: %bb.1\n    $w1 = MOV_ri_32 6\n  bb.1:\n    $r1 = MOV_ri 0\n',0),
]:
 out,r=pack_frame_webs(head+prefix+'    STW32 $w1, %stack.0, 0\n    $w3 = LDW32 %stack.0, 0\n')
 assert r.get('rematerialized',0)==expected,(name,r)
 cases.append(dict(case=name,rematerialized=expected))
for other,expected in [(6,1),(4,0)]:
 body='  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n    $w1 = MOV_ri_32 6\n  bb.2:\n    successors: %bb.3\n    $w1 = MOV_ri_32 '+str(other)+'\n  bb.3:\n    STW32 $w1, %stack.0, 0\n    $w3 = LDW32 %stack.0, 0\n'
 out,r=pack_frame_webs(head+body);assert r.get('rematerialized',0)==expected,(other,r)
 cases.append(dict(case='join '+str(other),rematerialized=expected))
Path('/workspaces/kprog-raw/vfhist13/unit-forward.json').write_text(json.dumps(cases,indent=2)+'\n')
print('cross-block word checks passed:',len(cases))
