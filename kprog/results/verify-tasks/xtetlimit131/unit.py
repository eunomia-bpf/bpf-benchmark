from pathlib import Path
import importlib.util,sys,json
W=Path('/var/tmp/kprog-worktrees/kprog-xtetlimit131');sys.path.insert(0,str(W/'kprog'))
s=importlib.util.spec_from_file_location('shape',W/'kprog/verifier_shaping.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
header="stack:\n  - { id: 1, type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\nbody:             |\n"
base='''  bb.0:
    successors: %bb.1
    $r2 = LD_imm64 @arena
    $r2 = ADD_ri killed $r2, 280
    STD $r2, %stack.1, 0
    JMP %bb.1
  bb.1:
    $r6 = LDD %stack.1, 0
'''
cases=[]
def check(name,body,expect):
 out,c=m.rematerialize_global_frame_values(header+body)
 assert bool(c)==expect,(name,c)
 if expect:
  assert '%stack.1' not in out
  assert '$r6 = LD_imm64 @arena' in out
 else:assert out==header+body
 cases.append(dict(name=name,changed=bool(c),changes=c))
check('constant symbol plus offset',base,True)
check('copy',base.replace('STD $r2','    $r3 = COPY $r2\n    STD $r3'),True)
check('multiple stores',base.replace('    JMP','    STD $r2, %stack.1, 0\n    JMP'),False)
check('partial store',base.replace('STD $r2','STW32 $w2'),False)
check('partial load',base.replace('$r6 = LDD','$w6 = LDW32'),False)
check('taken address',base+'    $r7 = MOV_rr %stack.1\n',False)
check('memory read',base.replace('LD_imm64 @arena','LDD $r1, 0'),False)
check('implicit overwrite',base.replace('    STD','    INLINEASM &"", implicit-def $r2\n    STD'),False)
check('narrow copy',base.replace('STD $r2','    $w3 = COPY $w2\n    STD $r3'),False)
check('volatile store',base.replace('STD $r2, %stack.1, 0','STD $r2, %stack.1, 0 :: (volatile store (s64))'),False)
check('reload before spill',base.replace('    $r2 = LD_imm64','    $r6 = LDD %stack.1, 0\n    $r2 = LD_imm64'),False)
check('branch after definition',base.replace('    successors: %bb.1','    successors: %bb.1, %bb.2',1)+'''  bb.2:
    successors: %bb.1
    JMP %bb.1
''',True)
# Entry branches around the definition: one predecessor does not initialize it.
bypass='''  bb.0:
    successors: %bb.1, %bb.2
    JEQ_ri $r1, 0, %bb.2
    JMP %bb.1
  bb.1:
    successors: %bb.2
    $r2 = LD_imm64 @arena
    STD $r2, %stack.1, 0
    JMP %bb.2
  bb.2:
    $r6 = LDD %stack.1, 0
'''
check('branch omits definition',bypass,False)
check('offset too large',base.replace('280','2147483648'),False)
check('negative offset',base.replace('280','-280'),True)
Path('/workspaces/kprog-raw/xtetlimit131/unit.json').write_text(json.dumps(cases,indent=2)+'\n');print(len(cases),'cases passed')
