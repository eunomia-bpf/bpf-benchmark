import itertools,json
from pathlib import Path
count=0
for seed in (0,1):
 for order in itertools.permutations(range(4)):
  for values in itertools.product((0,1),repeat=4):
   native=[seed]*4
   packed=69905 if seed else 0
   for lane,value in zip(order,values):
    native[lane]=value
    packed ^= (value ^ (packed >> 16)) << (4*lane)
    packed &=69905
    assert packed>>16==seed
    assert [(packed>>(4*i))&1 for i in range(4)]==native
    assert (all(native) if seed else any(native))==(packed==69905 if seed else packed!=0)
    count+=1
Path('/workspaces/kprog-raw/xtetlimit140/seed-prefix-summary.json').write_text(json.dumps(dict(prefix_comparisons=count,orders=24,seeds=2,passed=True),indent=2)+'\n')
print('one-write seed prefix comparisons',count)
