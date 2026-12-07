import itertools,json
from pathlib import Path
count=0
for seed in (0,15):
 for sequence in itertools.product(range(8),repeat=4):
  dense=seed;sparse=sum(((seed>>i)&1)<<(4*i) for i in range(4))
  for update in sequence:
   lane,value=divmod(update,2)
   dense=(dense&~(1<<lane))|(value<<lane)
   offset=4*lane
   sparse=((sparse&~(1<<offset))|(value<<offset))&4369
   assert [(dense>>i)&1 for i in range(4)]==[(sparse>>(4*i))&1 for i in range(4)]
   assert (dense==15)==(sparse==4369)
   assert (dense!=0)==(sparse!=0)
   count+=1
Path('/workspaces/kprog-raw/xtetlimit139/sparse-summary.json').write_text(json.dumps({'prefixes_compared':count,'seeds':[0,15],'passed':True},indent=2)+'\n')
print('sparse lane sequence prefixes',count)
