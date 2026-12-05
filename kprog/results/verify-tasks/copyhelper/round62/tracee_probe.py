import sys,re,json,gzip,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper62/kprog');import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/copyhelper62');tmp=Path('/var/tmp/kprog-tmp/copyhelper62');rows=[]
evidence=json.loads(gzip.decompress(Path('/workspaces/repository/kprog/results/verify-tasks/copyhelper/round58/frame-evidence.json.gz').read_bytes()))
for r in evidence:
 req=r['request'].split('-post-')[-1]
 if req not in ['3EJcuD','rLjXt6']:continue
 docs=Path(r['input_MIR']).read_text().split('\n---\n');changes=[]
 for i,d in enumerate(docs):
  if 'body:             |' in d:docs[i],c=v.reconstruct_affine_spill(d);changes+=c
 source=tmp/(req+'.affine.mir');source.write_text('\n---\n'.join(docs));arm=req=='rLjXt6';cmd=['llc-18','-O2' if arm else '-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog',str(source),'-o',str(tmp/(req+'.affine.frame.mir'))]
 if arm:cmd[1:1]=['-basic-block-sections=labels','-non-global-value-max-name-size=4294967295']
 with raw.joinpath(req+'.affine.log').open('w') as log:p=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 row=dict(request='post-'+req,changes=changes,exit_status=p.returncode,frames=[] if p.returncode else list(map(int,re.findall(r'stackSize:\s*(\d+)',(tmp/(req+'.affine.frame.mir')).read_text()))));rows.append(row);raw.joinpath('tracee-results.json').write_text(json.dumps(rows,indent=2));print(json.dumps(row),flush=True)
