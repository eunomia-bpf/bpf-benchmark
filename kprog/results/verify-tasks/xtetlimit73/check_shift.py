import json,random
from pathlib import Path
rng=random.Random(73);total=0
for bits in (8,16,32,64):
 mask=(1<<bits)-1
 values=list(range(1<<min(bits,12)))+[mask,mask-1]+[1<<b for b in range(64)]+[rng.getrandbits(64) for _ in range(2000)]
 for count in range(32 if bits<64 else 64):
  for value in values:
   old=((value & mask)<<count)&mask
   bounded=value & (mask>>count)
   new=bounded<<count
   assert old==new,(bits,count,value)
   assert new<=mask
   total+=1
p=Path('/workspaces/kprog-raw/xtetlimit73/shift-check.json')
p.write_text(json.dumps(dict(cases=total,widths=[8,16,32,64],identity='((x & mask) << c) & mask == (x & (mask >> c)) << c',status='passed'),indent=2)+'\n')
print('shift identity cases',total)
