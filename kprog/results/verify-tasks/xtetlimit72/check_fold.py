from itertools import product
from pathlib import Path
import json
checks=0;sequences=0
for mode in [0,1,2,5,6,7,0x80000000,0xffffffff]:
 m=int(mode==6)
 for length in range(9):
  for seq in product([0,1,None],repeat=length):
   packed=2*m;reference=m;old=3*m
   assert ((packed^(packed>>1))&1)==reference
   for event in seq:
    if event is None:
     reference=0;packed=(packed&2)|(packed>>1);old &= 2
    else:
     reference=(reference&event) if m else (reference|event)
     packed |= event^(packed>>1)
     low=old&1;old=(old&2)|((low&event)|((low^event)&((old>>1)^1)))
    assert 0<=packed<=3 and packed>>1==m
    assert ((packed^(packed>>1))&1)==reference==(old&1)
    checks+=1
   sequences+=1
out=dict(status='passed',modes=8,max_events=8,sequences=sequences,transition_checks=checks,events=['publish false','publish true','source zero-result call'])
Path('/workspaces/kprog-raw/xtetlimit72/fold-check.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
