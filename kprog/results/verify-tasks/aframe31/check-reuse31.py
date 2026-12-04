from pathlib import Path
import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-aframe28/kprog')
from verifier_shaping import reuse_frame_storage
def document(body, sizes=(8,8)):
 return 'stack:\n'+''.join(f"  - {{ id: {i}, name: '', type: default, offset: 0, size: {n}, alignment: 8,\n      stack-id: default, debug-info-location: '' }}\n" for i,n in enumerate(sizes))+'body:             |\n'+body
cases={
'disjoint':("  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n", True),
'overlap':("  bb.0:\n    STD $r1, %stack.0, 0\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.0, 0\n    $r2 = LDD %stack.1, 0\n", False),
'alias':("  bb.0:\n    STD $r1, %stack.0, 0\n    $r2 = FI_ri %stack.0, 0\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n", False),
'uninitialized':("  bb.0:\n    $r2 = LDD %stack.0, 0\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n", False),
'partial':("  bb.0:\n    STW32 $w1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n", False),
'join':("  bb.0:\n    successors: %bb.1, %bb.2\n  bb.1:\n    successors: %bb.2\n    STD $r1, %stack.0, 0\n  bb.2:\n    $r2 = LDD %stack.0, 0\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n", False),
'loop':("  bb.0:\n    successors: %bb.1\n    STD $r1, %stack.0, 0\n  bb.1:\n    successors: %bb.1, %bb.2\n    STD $r1, %stack.1, 0\n    $r2 = LDD %stack.1, 0\n  bb.2:\n    $r2 = LDD %stack.0, 0\n", False),
}
out=[]
for name,(body,expected) in cases.items():
 result,changes=reuse_frame_storage(document(body));assert bool(changes)==expected,(name,changes);out.append(dict(case=name,passed=True,reused=changes))
Path('/workspaces/kprog-raw/aframe22/aframe26/reuse31-checks.json').write_text(json.dumps(out,indent=2)+'\n')
print('passed',len(out))
