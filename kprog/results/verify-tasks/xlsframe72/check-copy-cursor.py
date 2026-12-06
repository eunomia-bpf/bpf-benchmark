import json
from pathlib import Path
maximum_at_four=0;four_cases=0
for length in range(4096):
 cursor=0
 if length>=8:
  while True:
   assert cursor+8<=length
   cursor+=8
   if cursor+8>length:break
 assert cursor==length//8*8
 if length&4:
  assert cursor+4<=length
  assert cursor|4==cursor+4
  maximum_at_four=max(maximum_at_four,cursor);four_cases+=1
  cursor|=4
 if length&2:
  assert cursor+2<=length
  cursor+=2
 if length&1:
  assert cursor+1==length
  cursor+=1
 assert cursor==length
out=dict(request='post-LSEu4v',length_values_checked=4096,four_byte_tail_cases=four_cases,maximum_cursor_at_four_byte_tail=maximum_at_four,cap_instructions=['P0x155d','P0x1563','P0x156d'],loop_instructions=['P0x158e','P0x1591','P0x1593','P0x159d','P0x15a1','P0x15a4','P0x15a6'],tail_instructions=['P0x15a8','P0x15e7','P0x15ed','P0x15f1'],result='passed',scope='Native instruction arithmetic after the recorded unsigned length cap; no B load')
Path('/workspaces/kprog-raw/xlsframe72/cursor-arithmetic.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
