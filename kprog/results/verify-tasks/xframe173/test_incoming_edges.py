import sys,re,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe173/kprog')
import verifier_shaping as v
r=Path('/workspaces/kprog-raw/xframe173');source=r/'fixture.c'
text='--- |\n  !1 = !DIFile(filename: "fixture.c", directory: "/tmp")\n  !2 = distinct !DISubprogram(file: !1)\n  !3 = !DILocation(line: 1, column: 1, scope: !2)\n---\nname: test\nstack:\n  - { id: 0, name: \'\', type: spill-slot, offset: 0, size: 8, alignment: 8, }\nbody:             |\n  bb.0:\n    successors: %bb.3\n    JMP %bb.3\n  bb.1:\n    successors: %bb.4\n    STD_imm 9, %stack.0, 0\n    JEQ_ri $r2, -184, %bb.4, debug-location !3\n    JMP %bb.4\n  bb.2:\n    successors:\n    $r0 = LDD %stack.0, 0\n    RET implicit $r0\n  bb.3:\n    successors: %bb.1, %bb.2\n    liveins: $r1, $r2\n    JEQ_ri $r1, 0, %bb.1\n    JMP %bb.2\n  bb.4:\n    successors:\n    $r0 = LDD %stack.0, 0\n    RET implicit $r0\n...\n'
out,records=v.retire_dead_pop_spills(text,source)
edges=[x for x in records if x.get('incoming_retirement')]
assert len(edges)==1 and edges[0]['predecessor']==3 and edges[0]['successor']==1
b=v.machine_blocks(out.split('body:             |',1)[1])
assert b[3]['successors']==[edges[0]['edge'],2]
assert not any('STD_imm 0' in line for line in b[2]['lines'])
partial=text.replace('    STD_imm 9, %stack.0, 0','    $w5 = LDB32 %stack.0, 7\n    STD_imm 9, %stack.0, 0')
assert not any(x.get('incoming_retirement') for x in v.retire_dead_pop_spills(partial,source)[1])
address=text.replace('    STD_imm 9, %stack.0, 0','    $r5 = MOV_rr %stack.0\n    STD_imm 9, %stack.0, 0')
assert not v.retire_dead_pop_spills(address,source)[1]
def execute(mir,cell,condition,sp):
 blocks=v.machine_blocks(mir.split('body:             |',1)[1]);n=0;regs={1:condition,2:sp}
 for _ in range(8):
  for line in blocks[n]['lines']:
   m=re.search(r'STD_imm (\d+), %stack.0, 0',line)
   if m:cell=int(m[1])
   if '$r0 = LDD %stack.0, 0' in line:regs[0]=cell
   m=re.search(r'JEQ_ri \$r(\d+), (-?\d+), %bb.(\d+)',line)
   if m and regs[int(m[1])]==int(m[2]):n=int(m[3]);break
   m=re.search(r'JMP %bb.(\d+)',line)
   if m:n=int(m[1]);break
   if line.strip().startswith('RET'):return regs[0]
  else:raise AssertionError('missing terminator')
 raise AssertionError('fixture did not return')
count=0
for cell in (0,1,255,4092,2**64-1):
 for condition in (0,1):
  for sp in (-184,-128):
   assert execute(text,cell,condition,sp)==execute(out,cell,condition,sp);count+=1
(r/'edge-tests.json').write_text(json.dumps(dict(status='passed',semantic_cases=count,checks=['split preserves other live successor','partial-byte read keeps whole slot','addressed storage unchanged']),indent=2)+'\n')
print('passed: incoming edge isolation, byte liveness, and',count,'native outcomes')
