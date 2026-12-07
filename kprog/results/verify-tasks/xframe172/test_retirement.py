import sys,re,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe172/kprog')
import verifier_shaping as v
root=Path('/workspaces/kprog-raw/xframe172')
source=root/'fixture.c';source.write_text('if (X86_SIM_L_STACK_SP() == -184LL) {\n')
text='''--- |
  !1 = !DIFile(filename: "fixture.c", directory: "/tmp")
  !2 = distinct !DISubprogram(file: !1)
  !3 = !DILocation(line: 1, column: 1, scope: !2)
---
name: test
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 8, alignment: 8, }
body:             |
  bb.0:
    successors: %bb.1, %bb.2
    liveins: $r1
    JEQ_ri $r1, -184, %bb.2, debug-location !3
  bb.1:
    successors:
    $r0 = LDD %stack.0, 0
    RET implicit $r0
  bb.2:
    successors:
    $r0 = MOV_ri 7
    RET implicit $r0
...
'''
out,records=v.retire_dead_pop_spills(text,source)
assert any(r.get('successor_entry') and r['block']==2 and r['dead_slots']==[0] for r in records)
blocks=v.machine_blocks(out.split('body:             |',1)[1]);assert not any('STD_imm' in l for l in blocks[1]['lines'])
assert sum('STD_imm' in l for l in blocks[2]['lines'])==1
# The alternative successor reads one byte of the slot; all eight stay live.
partial=text.replace('$r0 = MOV_ri 7','$w0 = LDB32 %stack.0, 7')
assert not v.retire_dead_pop_spills(partial,source)[1]
# An address computation removes the cell from private-spill eligibility.
addressed=text.replace('$r0 = MOV_ri 7','$r2 = MOV_rr %stack.0\n    $r0 = MOV_ri 7')
assert not v.retire_dead_pop_spills(addressed,source)[1]
# Shared predecessors are safe because the liveness is computed at target entry.
shared=text.replace('  bb.2:', '  bb.3:\n    successors: %bb.2\n    JMP %bb.2\n  bb.2:')
assert any(r.get('successor_entry') and r['block']==2 for r in v.retire_dead_pop_spills(shared,source)[1])
def execute(mir, stored, sp):
 blocks=v.machine_blocks(mir.split('body:             |',1)[1]);current=0;regs={1:sp};cell=stored
 for _ in range(4):
  target=None
  for line in blocks[current]['lines']:
   if 'STD_imm 0, %stack.0, 0' in line:cell=0
   if '$r0 = LDD %stack.0, 0' in line:regs[0]=cell
   if '$r0 = MOV_ri 7' in line:regs[0]=7
   if 'JEQ_ri $r1, -184, %bb.2' in line:target=2 if regs[1]==-184 else 1
   if line.strip().startswith('RET '):return regs[0]
  assert target is not None
  current=target
 raise AssertionError('fixture did not return')
# Execute original and transformed CFGs with identical native inputs.
for stored in (0,1,255,4092,2**64-1):
 for sp in (-184,-128):
  old=execute(text,stored,sp)
  new=execute(out,stored,sp)
  assert new==old
(root/'tests.json').write_text(json.dumps(dict(status='passed',checks=['live successor retained','dead successor canonicalized','partial byte live','addressed cell retained','shared successor safe'],native_outcomes=10),indent=2)+'\n')
print('passed: 5 liveness cases and 10 fixture outcomes')
