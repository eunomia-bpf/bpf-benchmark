from pathlib import Path
import re,json,hashlib
BASE=Path('/var/tmp/kprog-tmp')
SUFFIX='generate/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/generated'
def read(p):
 h,b=p.read_text().split('body:             |',1);blocks={};n=None
 for l in b.splitlines():
  m=re.match(r'  bb\.(\d+)',l)
  if m:n=int(m[1]);blocks[n]=[]
  elif n is not None:blocks[n].append(l)
 return h,blocks
head,before=read(BASE/'atetframe172'/SUFFIX/'trusted_arm64.bpf.before.mir')
ghead,greedy=read(BASE/'atetframe171'/SUFFIX/'trusted_arm64.bpf.greedy.mir')
_,ordered=read(BASE/'atetframe172'/SUFFIX/'trusted_arm64.bpf.ordered.mir')
defs={}
for n,ls in greedy.items():
 for l in ls:
  m=re.match(r'\s*%(\d+):\w+ = ',l)
  if m:defs.setdefault(m[1],[]).append(dict(block=n,line=l.strip()))
records=[]
for offset,slot in [(-520,495),(-776,527),(-784,528),(-792,529),(-800,530)]:
 refs=[dict(block=n,line=l.strip()) for n,ls in ordered.items() for l in ls if re.search(r'%stack\.'+str(slot)+r'(?!\d)',l)]
 stores=[r for r in refs if r['line'].startswith('STD')]
 record=dict(offset=offset,slot=slot,reference_count=len(refs),store_count=len(stores),references=refs if len(refs)<30 else refs[:2])
 if len(stores)==1:
  n=stores[0]['block'];a=[l for l in before[n] if re.match(r'\s*STD ',l)];b=[l for l in greedy[n] if re.match(r'\s*STD ',l)]
  ordinal=next(i for i,l in enumerate(a) if re.search(r'%stack\.'+str(slot)+r'(?!\d)',l));assert len(a)==len(b)
  record['before_store']=a[ordinal].strip();record['greedy_store']=b[ordinal].strip()
  m=re.search(r'STD %(\d+), %stack\.(\d+), 0',b[ordinal]);assert m
  value,gs=m.groups();record['greedy_slot']=int(gs)
  pending={value};retained={}
  for depth in range(5):
   following=set()
   for v in pending-retained.keys():
    retained[v]=defs.get(v,[])
    following.update(x for d in retained[v] for x in re.findall(r'%(\d+)',d['line'].split('=',1)[-1]))
   pending=following-retained.keys()
  record['virtual_definitions']=retained
  ids={x for ds in retained.values() for d in ds for x in re.findall(r'debug-location !(\d+)',d['line'])}
  record['debug_metadata']={x:re.search(r'^\s*!'+x+r' = .*$',ghead,re.M)[0].strip() for x in ids}
 records.append(record)
obj=Path('/workspaces/kprog-raw/atetframe172/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o')
r=dict(candidate='e8d4f60e337b5ec1899c418e91c70392d3e84160',request='post-BZEDvA',frame_bytes=800,object=str(obj),object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),records=records)
Path('/workspaces/kprog-raw/atetframe173/remaining-slots.json').write_text(json.dumps(r,indent=2)+'\n')
for r in records:print(json.dumps({k:v for k,v in r.items() if k not in ['references','virtual_definitions','debug_metadata']}))
