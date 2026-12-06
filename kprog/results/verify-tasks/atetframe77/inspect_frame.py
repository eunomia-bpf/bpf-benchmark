from pathlib import Path
import sys,json,re,subprocess,time,inspect,collections
raw=Path('/workspaces/kprog-raw/atetframe77')
scratch=Path('/var/tmp/kprog-tmp/atetframe77')
p=scratch/'captured/trusted_arm64.bpf.ordered.mir'
if not p.exists():raise SystemExit('ordered MIR not captured')
placed=scratch/'placed.mir'
cmd=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-non-global-value-max-name-size=4294967295','-start-before=prologepilog',str(p),'-stop-after=prologepilog','-o',str(placed)]
with (raw/'placement.log').open('w') as log:
 rc=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log).returncode
(raw/'placement.rc').write_text(str(rc)+'\n')
if rc:raise SystemExit(rc)
text=p.read_text();final=placed.read_text()
pattern=r'^  - \{ id: (\d+), name: ([^,]*), type: ([^,]*), offset: (-?\d+), size: (\d+), alignment: (\d+)'
def objects(s):
 h,b=s.split('body:             |',1)
 return [dict(zip(['id','name','type','offset','size','alignment'],[int(m[1]),m[2],m[3],int(m[4]),int(m[5]),int(m[6])])) for m in re.finditer(pattern,h,re.M)]
pre=objects(text);post=objects(final)
assert len(pre)==len(post),(len(pre),len(post))
for a,b in zip(pre,post):
 assert (a['size'],a['alignment'],a['type'])==(b['size'],b['alignment'],b['type'])
 b['source_id']=a['id'];b['accesses']=0;b['first_instruction']=None;b['last_instruction']=None;b['blocks']=set()
byid={o['source_id']:o for o in post}
body=text.split('body:             |',1)[1];number=None;instruction=0
for line in body.splitlines():
 m=re.match(r'  bb\.(\d+)',line)
 if m:number=int(m[1])
 if not line.startswith('    ') or line.lstrip().startswith(('successors:','liveins:')):continue
 instruction+=1
 for slot in set(map(int,re.findall(r'%stack\.(\d+)',line))):
  if slot not in byid:continue
  o=byid[slot];o['accesses']+=1;o['last_instruction']=instruction;o['blocks'].add(number)
  if o['first_instruction'] is None:o['first_instruction']=instruction
for o in post:o['blocks']=sorted(o['blocks'],key=lambda n:-1 if n is None else n)
(raw/'frame-objects.json').write_text(json.dumps(post,indent=2))
direct=[int(x) for x in re.findall(r'\$r10, (-\d+)\b',final.split('body:             |',1)[1])]
summary=dict(input=str(p),objects=len(post),minimum_direct_offset=min(direct,default=0),accesses_below_512=sum(x < -512 for x in direct),deep_objects=[o for o in post if o['offset'] < -512],total_object_bytes=sum(o['size'] for o in post),access_ranges='first and last instruction plus reference blocks, not inferred lifetime endpoints')
(raw/'actual-frame-summary.json').write_text(json.dumps(summary,indent=2))
print('objects',len(post),'bytes',summary['total_object_bytes'],'minimum',summary['minimum_direct_offset'],'deep',[(o['source_id'],o['offset'],o['size']) for o in summary['deep_objects']],flush=True)
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-atetframe75/kprog')
import verifier_shaping as v
source=inspect.getsource(v.reuse_frame_storage)
needle='    colors={}\n'
assert needle in source
source=source.replace(needle,"    Path('/workspaces/kprog-raw/atetframe77/placement-graph.json').write_text(json.dumps(dict(slots=slots,sizes=sizes,neighbors=neighbors)))\n"+needle)
exec(source,v.__dict__)
document=next(d for d in text.split('\n---\n') if 'body:             |' in d)
v.reuse_frame_storage(document)
graph=json.loads((raw/'placement-graph.json').read_text())
sys.path.insert(0,'/workspaces/kprog-raw/atetframe75')
from recolor import greedy,compact
before=greedy(graph['neighbors']);after=compact(graph['neighbors'],before)
assert all(not (graph['neighbors'][i]&(1<<j)) or after[i]!=after[j] for i in after for j in after if i!=j)
(raw/'recolor-summary.json').write_text(json.dumps(dict(nodes=len(before),before=max(before.values(),default=-1)+1,after=max(after.values(),default=-1)+1,colors=after)))
print('colors',max(before.values(),default=-1)+1,'->',max(after.values(),default=-1)+1,flush=True)
