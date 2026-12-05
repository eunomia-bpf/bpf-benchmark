from pathlib import Path
import sys
sys.path.insert(0,'kprog');import verifier_shaping as v
doc=next(d for d in Path('/var/tmp/kprog-tmp/achain1/retained/trusted_arm64.bpf.before.mir').read_text().split('\n---\n') if 'name:            trusted_arm64_arm64_sim_xdp' in d)
head=doc.split('body:             |',1)[0]
store='    STD_imm 0, %stack.0, 0\n';load='    $r1 = LDD %stack.0, 0\n'
cases=[
 ('initialized','  bb.0:\n'+store+load,True),
 ('uninitialized','  bb.0:\n'+load,False),
 ('branch-missing','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n'+store+'  bb.2:\n    successors: %bb.3\n  bb.3:\n'+load,False),
 ('branch-complete','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n'+store+'  bb.2:\n    successors: %bb.3\n'+store+'  bb.3:\n'+load,True),
 ('loop-missing','  bb.0:\n    successors: %bb.1\n  bb.1:\n    successors: %bb.1\n'+load+store,False),
 ('addressed','  bb.0:\n'+store+'    $r1 = MOV_rr %stack.0\n'+load,False),
 ('nonzero','  bb.0:\n    STD_imm 1, %stack.0, 0\n'+load,False),
]
for name,body,expected in cases:
 out,folded=v.fold_zero_frame_storage(head+'body:             |\n'+body)
 assert (0 in folded)==expected,(name,folded)
 if expected:assert '$r1 = MOV_ri 0' in out
print('boundary checks',len(cases),'passed')
Path('/workspaces/kprog-raw/achain2/checks.txt').write_text('7 boundary checks passed; Python compilation passed.\n')
