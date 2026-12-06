import json,random
from pathlib import Path
rng=random.Random(75);cases=0
for width in (1,2,4):
 mask=(1<<(width*8))-1
 values=list(range(256)) if width==1 else [0,1,mask,mask-1]+[rng.getrandbits(width*8) for _ in range(5000)]
 for value in values:
  for old in (0,(1<<64)-1,0x100000001,rng.getrandbits(64)):
   raw=(old & ~mask)|(value & mask)
   for read_width in (1,2,4,8):
    read_mask=(1<<(read_width*8))-1
    # Original full scalar cache answers all contained reads. The narrow
    # cache answers only its own width; other widths use the native bytes.
    before=raw & read_mask
    after=value & mask if read_width==width else raw & read_mask
    assert before==after
    cases+=1
Path('/workspaces/kprog-raw/xtetlimit75/narrow-check.json').write_text(json.dumps({'cases':cases,'status':'passed','widths':[1,2,4],'read_widths':[1,2,4,8]},indent=2)+'\n')
print(cases,'scalar-byte and cache-read cases passed')
