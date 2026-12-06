from pathlib import Path
import sys,json
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe87/kprog')
from verifier_shaping import rematerialize_frame_values
head='---\nstack:\n'+''.join(f"  - {{ id: {i}, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default, callee-saved-register: '', callee-saved-restored: true,\n      debug-info-variable: '', debug-info-expression: '', debug-info-location: '' }}\n" for i in range(3))+'body:             |\n'
def join(left,right,mid='',tail=''):
 return f'''  bb.0:
    successors: %bb.1, %bb.2
    STD $r7, %stack.1, 0
    STD $r8, %stack.2, 0
  bb.1:
    successors: %bb.3
{left}  bb.2:
    successors: %bb.3
{right}  bb.3:
{mid}    STD $r1, %stack.0, 0
{tail}    $r2 = LDD %stack.0, 0
    RET $r2
'''
a='    $r1 = LDD %stack.1, 0\n';b='    $r1 = LDD %stack.2, 0\n'
cases=[('equal_roots',join(a,a),1),('different_roots',join(a,b),0),('missing_root',join(a,''),0),('same_offset',join(a+'    $r1 = ADD_ri $r1, 8\n',a+'    $r1 = ADD_ri $r1, 8\n'),1),('different_offset',join(a,a+'    $r1 = ADD_ri $r1, 8\n'),0),('root_write_before_store',join(a,a,mid='    STD $r4, %stack.1, 0\n'),0),('root_write_after_store',join(a,a,tail='    STD $r4, %stack.1, 0\n'),0),('call_clobber',join(a,a,mid='    JAL 1, implicit-def $r1\n'),0),('copy',join(a,a,mid='    $r4 = COPY $r1\n    $r1 = COPY $r4\n'),1),('truncate',join(a,a,mid='    $w1 = COPY $w1\n'),1),('unknown_cycle',join(a,a).replace('  bb.3:\n','  bb.3:\n    successors: %bb.3\n').replace(a,'',1).replace(a,'',1),0)]
cases.extend([('volatile_root',join(a,a).replace('LDD %stack.1, 0','LDD %stack.1, 0 :: (volatile load (s64))'),0),('volatile_snapshot',join(a,a).replace('STD $r1, %stack.0, 0','STD $r1, %stack.0, 0 :: (volatile store (s64))'),0)])
rows=[]
for name,body,want in cases:
 out,changes=rematerialize_frame_values(head+body);got=[x for x in changes if x['slot']==0]
 assert len(got)==want,(name,changes)
 if name=='truncate':assert '$w2 = LDW32 %stack.1, 0' in out
 rows.append(dict(case=name,removed_snapshot=bool(got),passed=True))
body='  bb.0:\n    STD $r7, %stack.1, 0\n    $r1 = LDD %stack.1, 0\n    successors: %bb.1\n'
for i in range(1,1501):body+=f'  bb.{i}:\n    successors: %bb.{i+1}\n'
body+='  bb.1501:\n    STD $r1, %stack.0, 0\n    $r2 = LDD %stack.0, 0\n    RET $r2\n'
out,changes=rematerialize_frame_values(head+body);assert any(x['slot']==0 for x in changes)
rows.append(dict(case='1501_block_chain',removed_snapshot=True,passed=True))
Path('/workspaces/kprog-raw/xlsframe87/root-checks.json').write_text(json.dumps(rows,indent=2)+'\n');print(len(rows),'frame-root traversal checks passed')
