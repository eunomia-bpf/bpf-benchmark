import sys
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xregress4/kprog')
from verifier_shaping import lower_text
fixture="""name: test
stack:
  - { id: 0, name: '', type: spill-slot, offset: 0, size: 4, alignment: 8, debug-info-location: '' }
  - { id: 1, name: '', type: spill-slot, offset: 0, size: 4, alignment: 8, debug-info-location: '' }
body:             |
  bb.0:
    liveins: $r1, $r2
    STW32 $w1, %stack.0, 0, debug-location LOCATION
    STW32 $w2, %stack.1, 0, debug-location LOCATION
    $w3 = LDW32 %stack.0, 0, debug-location LOCATION
    $w4 = LDW32 %stack.1, 0, debug-location LOCATION
    $r0 = ADD_rr $r3, $r4
    RET implicit $r0
"""
a,ar=lower_text(fixture.replace('LOCATION','!123'),0,1)
for location in ('!DILocation(line: 7545, scope: !8216)', '!DILocation(line: 7, column: 3, scope: !8, inlinedAt: !9)'):
 b,br=lower_text(fixture.replace('LOCATION',location),0,1)
 assert a==b and len(ar)==len(br)==4
print('2 inline debug locations: packed machine instructions match numeric debug locations')
