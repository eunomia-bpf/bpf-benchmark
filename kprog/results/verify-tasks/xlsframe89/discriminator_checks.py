from pathlib import Path
import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe89/kprog')
from scalar_payload_layout import low_byte_discriminator_loads
from verifier_shaping import machine_blocks,register_effects
cases={
'local':('  bb.0:\n    $w0 = LDW32 %stack.0, 0\n    $w1 = AND_ri_32 $w0, 255\n    JNE_ri_32 $w1, 4, %bb.1\n  bb.1:\n',True),
'cross_block':('  bb.0:\n    successors: %bb.1\n    $w0 = LDW32 %stack.0, 0\n  bb.1:\n    successors: %bb.2\n    $w1 = COPY $w0\n  bb.2:\n    $w1 = AND_ri_32 $w1, 255\n    JNE_ri_32 $w1, 4, %bb.3\n  bb.3:\n',True),
'caller_saved':('  bb.0:\n    successors: %bb.1\n    $w0 = LDW32 %stack.0, 0\n    JAL 113\n  bb.1:\n    $w1 = AND_ri_32 $w0, 255\n    JNE_ri_32 $w1, 4, %bb.2\n  bb.2:\n',False),
'callee_saved':('  bb.0:\n    successors: %bb.1\n    $w7 = LDW32 %stack.0, 0\n    JAL 113\n  bb.1:\n    $w1 = AND_ri_32 $w7, 255\n    JNE_ri_32 $w1, 4, %bb.2\n  bb.2:\n',True),
'clobber':('  bb.0:\n    successors: %bb.1\n    $w0 = LDW32 %stack.0, 0\n    $w0 = MOV_ri_32 0\n  bb.1:\n    $w1 = AND_ri_32 $w0, 255\n    JNE_ri_32 $w1, 4, %bb.2\n  bb.2:\n',False),
'no_mask':('  bb.0:\n    $w0 = LDW32 %stack.0, 0\n    JNE_ri_32 $w0, 4, %bb.1\n  bb.1:\n',False),
'loop':('  bb.0:\n    successors: %bb.1\n    $w7 = LDW32 %stack.0, 0\n  bb.1:\n    successors: %bb.1, %bb.2\n  bb.2:\n    $w1 = AND_ri_32 $w7, 255\n    JNE_ri_32 $w1, 4, %bb.3\n  bb.3:\n',True),
'copy_after_mask':('  bb.0:\n    successors: %bb.1\n    $w7 = LDW32 %stack.0, 0\n    $w7 = AND_ri_32 $w7, 255\n  bb.1:\n    $w1 = MOV_rr_32 $w7\n    JNE_ri_32 $w1, 4, %bb.2\n  bb.2:\n',True)}
cases.update({
'zero_direct':('  bb.0:\n    $w0 = LDW32 %stack.0, 0\n    JNE_ri_32 $w0, 0, %bb.1\n  bb.1:\n',True),
'zero_cross_block':('  bb.0:\n    successors: %bb.1\n    $w7 = LDW32 %stack.0, 0\n  bb.1:\n    $w0 = COPY $w7\n    JEQ_ri_32 $w0, 0, %bb.2\n  bb.2:\n',True),
'zero_call_clobber':('  bb.0:\n    $w0 = LDW32 %stack.0, 0\n    JAL 113\n    JNE_ri_32 $w0, 0, %bb.1\n  bb.1:\n',False),
'zero_write_clobber':('  bb.0:\n    $w7 = LDW32 %stack.0, 0\n    $w7 = MOV_ri_32 0\n    JNE_ri_32 $w7, 0, %bb.1\n  bb.1:\n',False),
'zero_masked':('  bb.0:\n    $w7 = LDW32 %stack.0, 0\n    $w0 = AND_ri_32 $w7, 255\n    JNE_ri_32 $w0, 0, %bb.1\n  bb.1:\n',True),
'zero_other_transform':('  bb.0:\n    $w7 = LDW32 %stack.0, 0\n    $w0 = ADD_ri_32 $w7, 1\n    JNE_ri_32 $w0, 0, %bb.1\n  bb.1:\n',False),
})
rows=[]
for name,(body,want) in cases.items():
 result=low_byte_discriminator_loads(body,machine_blocks,register_effects)
 assert bool(result)==want,(name,result)
 rows.append(dict(case=name,protected=bool(result),passed=True))
Path('/workspaces/kprog-raw/xlsframe89/discriminator-checks.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows),'CFG discriminator checks passed')
