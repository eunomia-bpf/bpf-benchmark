import gzip,re,json,sys,collections
from pathlib import Path
records=[];cur=None;block='';index=0
with gzip.open(sys.argv[1],'rt',errors='replace') as f:
 for lineno,l in enumerate(f,1):
  m=re.match(r'# Machine code for function (.*?):',l)
  if m:
   if cur:records.append(cur)
   cur=dict(function=m[1],objects={},references={},instructions=0);index=0;continue
  if cur is None:continue
  m=re.match(r'\s+fi#(\d+): size=(\d+), align=(\d+)',l)
  if m:
   slot,size,align=map(int,m.groups());cur['objects'][slot]=dict(id=slot,bytes=size,alignment=align);continue
  m=re.match(r'bb\.(\d+)([^:]*)',l)
  if m:block=m.group(0)
  if re.match(r'\s+(?:\$r\d+ = |[A-Z][A-Za-z_0-9]* )',l):index+=1
  for slot in set(map(int,re.findall(r'%stack\.(\d+)',l))):
   r=cur['references'].setdefault(slot,dict(id=slot,first_instruction=index,last_instruction=index,first_log_line=lineno,last_log_line=lineno,first_block=block,last_block=block,references=0,first_operation=l.strip().split(', debug-location')[0][:180],last_operation=''))
   r.update(last_instruction=index,last_log_line=lineno,last_block=block,last_operation=l.strip().split(', debug-location')[0][:180]);r['references']+=1
  cur['instructions']=index
if cur:records.append(cur)
for r in records:
 objects=r.pop('objects');refs=r.pop('references')
 r['objects']=sorted(objects.values(),key=lambda o:(-o['bytes'],o['id']))
 r['object_count']=len(objects);r['object_bytes']=sum(o['bytes'] for o in objects.values())
 r['referenced_unlisted_slots']=[v for k,v in refs.items() if k not in objects]
 r['largest_object_ranges']=[dict(**o,range=refs.get(o['id'])) for o in r['objects'][:12]]
 r['longest_reference_ranges']=sorted(refs.values(),key=lambda x:x['first_instruction']-x['last_instruction'])[:12]
 r['all_reference_ranges']=list(refs.values())
Path(sys.argv[2]).write_text(json.dumps(dict(stage='MIR before frame layout; instruction ranges are textual references, not liveness proofs',functions=records),indent=2)+'\n')
for r in records:print(json.dumps({k:r[k] for k in ('function','object_count','object_bytes','instructions')}))
