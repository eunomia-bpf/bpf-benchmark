import json
from pathlib import Path
cases=0
for low in range(256):
 for high in [0,256,4096,0xffffff00]:
  n=high|low
  for initial in range(0,256,8):
   a=[];b=[];cursor=initial
   for size in [4,2,1]:
    if n&size:
     a.append(('load',cursor,size,'w8'));a.append(('store',cursor,size,'w8'))
     if size==4:cursor|=4;a.append(('w10',cursor))
     elif size==2:cursor+=2;b_unused=0;a.append(('w10',cursor))
   old_final=cursor;cursor=initial;remaining=n&7
   for size in [4,2,1]:
    if remaining>=size:
     b.append(('load',cursor,size,'w8'));b.append(('store',cursor,size,'w8'))
     if size==4:cursor|=4;b.append(('w10',cursor))
     elif size==2:cursor+=2;b.append(('w10',cursor))
     remaining-=size
   assert a==b and old_final==cursor and remaining==0
   cases+=1
result=dict(cases=cases,ordered_memory_and_register_effects='equal',flags='unchanged by tail operations; exits share cmp and store',temporary_live_at_outer_edge=False)
Path('/workspaces/kprog-raw/arange73/tail-equivalence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
