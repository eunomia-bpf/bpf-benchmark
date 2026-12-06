"""Retain completed allocation measurements and stream MIR frame definitions."""
import json,re,time,os,shutil
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe224');T=Path('/var/tmp/kprog-tmp/aframe224')
cases=['helper-basic','helper-greedy','entry-basic']
while cases:
 for case in list(cases):
  result=R/(case+'.json')
  if not result.exists():continue
  record=json.loads(result.read_text())
  source=T/(case+'.mir'); destination=R/(case+'.mir')
  if record['returncode']==0 and source.exists():
   # Cross-filesystem move leaves one canonical product after completion.
   shutil.move(source,destination)
   functions=[];current=None;body=False
   with destination.open() as f:
    for line in f:
     if line.startswith('name:'):
      current=dict(name=line.split(':',1)[1].strip(),machine_instructions=0,frame_objects=0,defined_frame_bytes=0,largest_frame_object=0);functions.append(current);body=False
     elif current is not None:
      if line.startswith('body:'):body=True
      elif body:
       if line.startswith('    ') and not line.lstrip().startswith((';','liveins:','successors:')) and line.strip():current['machine_instructions']+=1
      elif 'size:' in line:
       match=re.search(r'\bsize: (\d+)',line)
       if match:
        size=int(match.group(1));current['frame_objects']+=1;current['defined_frame_bytes']+=size;current['largest_frame_object']=max(current['largest_frame_object'],size)
   record.update(mir=str(destination),pre_frame_inventory=functions,frame_note='Definitions before frame shaping and PEI; these bytes are not final frame sizes.')
  (R/(case+'-summary.json')).write_text(json.dumps(record,indent=2)+'\n')
  cases.remove(case)
 if cases:time.sleep(5)
(R/'collection-complete.json').write_text(json.dumps(dict(completed=time.time()))+'\n')
