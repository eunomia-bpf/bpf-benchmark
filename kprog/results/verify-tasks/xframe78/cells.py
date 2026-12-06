import collections,json,re
from pathlib import Path
s=Path('/var/tmp/kprog-tmp/xframe78');r=Path('/workspaces/kprog-raw/xframe78')
result=[]
for key in ['combined','reused']:
 text=(s/(key+'.packed.mir')).read_text();docs=text.split('\n---\n')
 for doc in docs:
  if 'body:             |' not in doc:continue
  head,body=doc.split('body:             |',1)
  declarations=[]
  for m in re.finditer(r'^  - \{ id: (\d+),[^\n]*\n(?:[^\n]*\n)*?[^\n]*\}\n',head,re.M):
   fields=dict(re.findall(r'([\w-]+): ([^,\n}]+)',m[0]))
   if 'size' in fields and fields.get('type') in ['spill-slot','default']:declarations.append(dict(slot=int(fields['id']),bytes=int(fields['size']),offset=int(fields.get('offset','0'))))
  counts=collections.Counter();first={};last={};block=None;index=-1
  for line in body.splitlines():
   if m:=re.match(r'  bb\.(\d+)',line):block=int(m[1]);index=-1
   else:index+=1
   for slot in set(map(int,re.findall(r'%stack\.(\d+)',line))):counts[slot]+=1;first.setdefault(slot,dict(block=block,index=index));last[slot]=dict(block=block,index=index)
  for x in declarations:x.update(references=counts[x['slot']],first=first.get(x['slot']),last=last.get(x['slot']))
  result.append(dict(stage=key,frame=json.loads((r/'focused-measurement.json').read_text())['layouts'][key]['frames'][0],cells=sorted(declarations,key=lambda x:(-x['bytes'],-x['references'],x['slot']))))
(r/'frame-cells.json').write_text(json.dumps(result,indent=2)+'\n')
for x in result:print(json.dumps(dict(stage=x['stage'],frame=x['frame'],cells=len(x['cells']),bytes=sum(c['bytes'] for c in x['cells']),largest=x['cells'][:8])))
