import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1] if len(sys.argv)>1 else '/workspaces/repository')/'kprog'))
from verifier_shaping import reconstruct_constant_regions
head="""stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,
      stack-id: default, callee-saved-register: '', callee-saved-restored: true,
      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }
body:             |
"""
def run(name,body,expected):
 text,changes=reconstruct_constant_regions(head+body)
 assert len(changes)==expected,(name,changes)
 return dict(case=name,reconstructed=len(changes))
store="    $r1 = LD_imm64 @arena\n    $r1 = ADD_ri killed $r1, 296\n    STD killed $r1, %stack.0, 0\n"
other="    STD killed $r2, %stack.0, 0\n"
load="    $r3 = LDD %stack.0, 0\n"
results=[]
results.append(run('disjoint-definitions','  bb.0:\n    successors: %bb.1\n'+store+'  bb.1:\n'+load+'  bb.2:\n'+other,1))
results.append(run('unknown-reaching-definition','  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.3\n'+store+'  bb.2:\n    successors: %bb.3\n'+other+'  bb.3:\n'+load,0))
results.append(run('entry-path-without-store','  bb.0:\n    successors: %bb.1, %bb.3\n  bb.1:\n    successors: %bb.3\n'+store+'  bb.3:\n'+load+'  bb.4:\n'+other,0))
results.append(run('loop-redefinition','  bb.0:\n    successors: %bb.1\n'+store+'  bb.1:\n    successors: %bb.2\n'+load+'  bb.2:\n    successors: %bb.1\n'+other,0))
results.append(run('partial-access','  bb.0:\n    successors: %bb.1\n'+store+'    STW32 $w2, %stack.0, 0\n  bb.1:\n'+load+'  bb.2:\n'+other,0))
results.append(run('register-clobber','  bb.0:\n    successors: %bb.1\n'+store.replace('    STD','    $r1 = LDD %stack.1, 0\n    STD')+'  bb.1:\n'+load+'  bb.2:\n'+other,0))
print(json.dumps(results))
