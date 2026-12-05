import sys,json,subprocess,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper61/kprog');import verifier_shaping as v
out=Path('/workspaces/kprog-raw/copyhelper61');tmp=Path('/var/tmp/kprog-tmp/copyhelper61')
summary=[]
for request in ['fg2gAp','vGBOlO']:
 source=Path('/var/tmp/kprog-tmp/copyhelper58/x86/x86_kvm_corpus_20261201_164031_677736-post-'+request+'/generated/trusted_x86.bpf.packed.mir')
 docs=source.read_text().split('\n---\n');changes=[]
 for i,d in enumerate(docs):
  if 'body:             |' in d:
   docs[i],c=v.reconstruct_scalar_selection(d);changes.extend(c)
 shaped=tmp/(request+'.mir');shaped.write_text('\n---\n'.join(docs))
 with (out/(request+'.lower.log')).open('w') as log:
  proc=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096',
    '-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog',
    str(shaped),'-o',str(tmp/(request+'.frame.mir'))],stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
 row=dict(request='post-'+request,reconstruction=changes,exit_status=proc.returncode)
 if proc.returncode==0:
  row['frames']=list(map(int,re.findall(r'stackSize:\s*(\d+)',(tmp/(request+'.frame.mir')).read_text())))
 summary.append(row);(out/'measurements.json').write_text(json.dumps(summary,indent=2))
 print(json.dumps(row),flush=True)
