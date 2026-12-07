from pathlib import Path
import json,re
R=Path('/workspaces/kprog-raw/aframe320')
report={}
for task in ['aframe315','aframe319','aframe320']:
 p=Path('/workspaces/kprog-raw')/task/'new-frames.log'
 if not p.exists(): continue
 objects=[]; functions=[]
 for line in p.read_text().splitlines():
  m=re.match(r'object=(\d+) (allocation=(\S+)|kind=(\S+)) bytes=(\d+) offset=(-?\d+)',line)
  if m:
   name=m[3] or m[4]
   group='spill' if m[4]=='spill' else 'memory-result' if 'probe_scratch' in name or 'memory_value' in name else 'capture' if name=='capture.compact' else 'other'
   objects.append(dict(index=int(m[1]),name=name,group=group,bytes=int(m[5]),offset=int(m[6])))
  m=re.match(r'function=(\S+) final_stack_bytes=(\d+)',line)
  if m:
   totals={};counts={}
   for o in objects:
    totals[o['group']]=totals.get(o['group'],0)+o['bytes'];counts[o['group']]=counts.get(o['group'],0)+1
   functions.append(dict(function=m[1],frame=int(m[2]),bytes_by_group=totals,objects_by_group=counts,objects=objects));objects=[]
 report[task]=functions
(R/'frame-object-comparison.json').write_text(json.dumps(report,indent=2)+'\n')
for task,fs in report.items():
 for f in fs:print(task,'frame',f['frame'],'groups',f['bytes_by_group'])
