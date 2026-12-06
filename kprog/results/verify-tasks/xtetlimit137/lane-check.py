import json
from pathlib import Path
count=0
for lanes in range(16):
 for lane in range(4):
  for value in (0,1):
   old=lanes ^ ((((lanes >> lane)^value)&1)<<lane)
   new=(lanes & ~(1<<lane)) | (value<<lane)
   assert new==old
   assert 0<=new<=15
   assert [(new>>i)&1 for i in range(4)]==[value if i==lane else (lanes>>i)&1 for i in range(4)]
   count+=1
Path('/workspaces/kprog-raw/xtetlimit137/lane-summary.json').write_text(json.dumps({'exhaustive_lane_assignments':count,'seeds':[0,15],'passed':True},indent=2)+'\n')
print('exact lane assignment comparisons',count)
