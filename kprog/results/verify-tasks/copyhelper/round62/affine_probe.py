import sys,re,json,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper62/kprog');import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/copyhelper62');tmp=Path('/var/tmp/kprog-tmp/copyhelper62');rows=[]
for req in ['fg2gAp','vGBOlO']:
 docs=Path('/var/tmp/kprog-tmp/copyhelper61/'+req+'.mir').read_text().split('\n---\n');changes=[]
 for i,d in enumerate(docs):
  if 'body:             |' in d:docs[i],c=v.reconstruct_affine_spill(d);changes+=c
 p=tmp/(req+'.affine.mir');p.write_text('\n---\n'.join(docs))
 with raw.joinpath(req+'.affine.log').open('w') as log:r=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(tmp/(req+'.affine.frame.mir'))],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 row=dict(request='post-'+req,changes=changes,exit_status=r.returncode,frames=[] if r.returncode else list(map(int,re.findall(r'stackSize:\s*(\d+)',(tmp/(req+'.affine.frame.mir')).read_text()))));rows.append(row);raw.joinpath('affine-results.json').write_text(json.dumps(rows,indent=2));print(json.dumps(row),flush=True)
