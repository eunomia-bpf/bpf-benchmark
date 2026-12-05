import sys,gzip,re,json
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xlsframe1/kprog');import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/xlsframe4');tmp=Path('/var/tmp/kprog-tmp/xlsframe4');tmp.mkdir(parents=True,exist_ok=True)
s=gzip.open('/workspaces/kprog-raw/xlsframe3/post-LSEu4v.packed.mir.gz','rt').read();head,body=s.rsplit('body:             |',1)
ids=[int(x) for x in re.findall(r'^  - \{ id: (\d+),',head,re.M)]
rows=json.loads((raw/'slot-map.json').read_text())
for row in rows:row['frame_slot']=ids.index(row['machine_slot'])
(raw/'slot-map.json').write_text(json.dumps(rows,indent=2))
changed=[]
for i,doc in enumerate(s.split('\n---\n')):
 if 'body:             |' not in doc:continue
 out,changes=v.reuse_frame_storage(doc);changed+=changes
 (tmp/'reused.mir').write_text(s.replace(doc,out))
print('reuse',json.dumps(changed))
lines=body.splitlines();full=[]
for i,l in enumerate(lines):
 if re.search(r'%stack\.1344\b',l) and re.search(r'\b(?:STD|LDD)\b',l):full.append(dict(instruction=i,context=lines[max(0,i-4):i+2]))
(raw/'slot1344-full.json').write_text(json.dumps(full,indent=2))
print('slot1344 full',json.dumps(full[:3]))
