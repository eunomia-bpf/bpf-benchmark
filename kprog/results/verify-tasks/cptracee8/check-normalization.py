import sys,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-cptracee8/kprog')
from verifier_shaping import reuse_frame_storage,machine_blocks
head='stack:\n'+''.join('  - { id: %d, type: spill-slot, offset: 0, size: 8, alignment: 8,\n      stack-id: default }\n'%i for i in range(2))
body='''body:             |
  bb.0:
    successors: %bb.1
    STD $r2, %stack.0, 0
    STD $r3, %stack.1, 0
    $r4 = LDD %stack.0, 0
    JMP %bb.1
  bb.1:
    successors: %bb.2
    liveins: $r1
    $r5 = LDD %stack.1, 0
    STD $r3, %stack.0, 0
    $r4 = LDD %stack.0, 0
    JMP %bb.2
  bb.2:
    successors: %bb.1
    JMP %bb.1
'''
result,changes=reuse_frame_storage(head+body,clear_dead_loops=True)
clears=[x for x in changes if 'clear_dead_loop_header' in x]
assert clears==[dict(storage=0,clear_dead_loop_header=1)],clears
block=machine_blocks(result.split('body:             |',1)[1])[1]['lines']
assert block.index('    liveins: $r1')<block.index('    STD_imm 0, %stack.0, 0')<block.index('    $r5 = LDD %stack.1, 0')
assert 'STD_imm 0, %stack.1' not in result
# A low-word read keeps the entire wide cell protected.
partial=body.replace('$r5 = LDD %stack.1, 0','$w5 = LDW32 %stack.0, 0')
_,changes=reuse_frame_storage(head+partial,clear_dead_loops=True)
assert not any(x.get('storage')==0 and 'clear_dead_loop_header' in x for x in changes),changes
out=dict(dead_cell_cleared=True,live_cell_preserved=True,low_word_preserved=True,metadata_precedes_instructions=True)
Path('/workspaces/kprog-raw/cptracee8/normalization-check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
