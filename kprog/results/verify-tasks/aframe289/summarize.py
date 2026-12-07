import collections,gzip,json,re
from pathlib import Path
raw=Path('/workspaces/kprog-raw/aframe289');objects=[];first=[];diagnostics=collections.Counter();blocks=0;instructions=0
with gzip.open(raw/'codegen-1.log.gz','rt') as log:
 for line_no,line in enumerate(log,1):
  match=re.match(r'\s+fi#(\d+): size=(\d+), align=(\d+)',line)
  if match:
   slot,size,align=map(int,match.groups());objects.append(dict(id=slot,bytes=size,alignment=align))
  if re.match(r'^bb\.\d+',line):blocks+=1
  if re.match(r'^\s+[^;\s].*\b(debug-location|::)',line):instructions+=1
  if line.startswith('error:'):
   m=re.search(r':(\d+):(\d+): in function (.*?): (.*)',line)
   if m:
    source,column,function,reason=m.groups();diagnostics[(int(source),function,reason)]+=1
    if len(first)<5:first.append(dict(log_line=line_no,source_line=int(source),function=function,reason=reason))
record=dict(request='post-5VMIVk',source_commit='359f85e7f9',stage='machine objects before prologepilog; no assigned-offset or overlap claim',object_count=len(objects),object_bytes=sum(x['bytes'] for x in objects),largest_objects=sorted(objects,key=lambda x:-x['bytes'])[:12],blocks=blocks,first_diagnostics=first,diagnostic_groups=[dict(source_line=k[0],function=k[1],reason=k[2],count=v) for k,v in diagnostics.items()])
(raw/'stack-summary.json').write_text(json.dumps(record,indent=2)+'\n')
(raw/'machine-objects.json').write_text(json.dumps(objects,indent=2)+'\n')
print(json.dumps(dict(objects=len(objects),bytes=record['object_bytes'],first_source_line=first[0]['source_line'] if first else None,diagnostics=sum(diagnostics.values()))))
