from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'kprog'))
from verifier_shaping import machine_blocks
from paired_scalar_reloads import recover_paired_scalar_reloads as recover
head='@__kprog_scalar_spills = internal global [2 x i64] zeroinitializer\nbody:             |\n'
pair='    $r1 = LD_imm64 @__kprog_scalar_spills\n    STW32 $w2, killed $r1, 0\n    STD $r2, %stack.7, 0\n'
load='    $r3 = LD_imm64 @__kprog_scalar_spills\n    $w3 = LDW32 killed $r3, 0\n'
def check(name,body,count,extra=()):
 d=head+body
 out,rows=recover(d,machine_blocks,module_documents=[d,*extra])
 assert len(rows)==count,(name,rows)
 if count:assert '$w3 = AND_ri_32 $w3, -1' in out and '$r3 = LDD %stack.7, 0' in out
 print(name,'passed')
check('paired same block','  bb.0:\n'+pair+load,1)
check('uninitialized','  bb.0:\n'+load,0)
check('partial overwrite','  bb.0:\n'+pair+'    STB32 $w0, %stack.7, 3\n'+load,0)
check('overlap map write','  bb.0:\n'+pair+'    $r1 = LD_imm64 @__kprog_scalar_spills\n    STD $r0, killed $r1, 0\n'+load,0)
check('join both paired','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n'+pair+'  bb.2:\n    successors: %bb.3\n'+pair+'  bb.3:\n'+load,1)
check('join missing pair','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n'+pair+'  bb.2:\n    successors: %bb.3\n  bb.3:\n'+load,0)
check('loop entry undefined','  bb.0:\n    successors: %bb.1\n  bb.1:\n    successors: %bb.1\n'+load+pair,0)
check('loop entry paired','  bb.0:\n    successors: %bb.1\n'+pair+'  bb.1:\n    successors: %bb.1\n'+load,1)
check('escaped spill address','  bb.0:\n'+pair+'    $r4 = MOV_rr %stack.7\n'+load,0)
check('escaped map address','  bb.0:\n'+pair+'    $r4 = LD_imm64 @__kprog_scalar_spills\n    JAL 1, implicit $r4\n'+load,0)
check('callee writes map','  bb.0:\n'+pair+load,0,(head+'  bb.9:\n'+pair,))

check('unrelated array write','  bb.0:\n'+pair+'    $r1 = LD_imm64 @__kprog_scalar_spills\n    STW32 $w0, killed $r1, 8\n'+load,1)
check('overlapping partial array word','  bb.0:\n'+pair+'    $r1 = LD_imm64 @__kprog_scalar_spills\n    STW32 $w0, killed $r1, 2\n'+load,0)
check('after external helper','  bb.0:\n'+pair+'    JAL 113, implicit-def $r0, implicit-def $r1\n'+load,1)
check('shadow changes then repaired','  bb.0:\n'+pair+'    STD_imm 0, %stack.7, 0\n'+pair+load,1)
check('shadow changes after join','  bb.0:\n'+pair+'    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n  bb.2:\n    successors: %bb.3\n    STB32 $w0, %stack.7, 0\n  bb.3:\n'+load,0)
