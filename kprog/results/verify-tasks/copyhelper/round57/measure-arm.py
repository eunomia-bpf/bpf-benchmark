import sys,json,re,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper57/kprog')
import verifier_shaping as v
raw=Path('/workspaces/kprog-raw/copyhelper57');scratch=Path('/var/tmp/kprog-tmp/copyhelper57/arm64');scratch.mkdir(parents=True,exist_ok=True)
source=Path('/var/tmp/kprog-tmp/copyhelper56/rLjXt6/trusted_arm64.bpf.before.mir')
if not source.exists():source=source.with_name('trusted_arm64.bpf.ordered.mir')
original=source.read_text();records=[]
for name in ('baseline','reuse','split-reuse','automatic'):
 docs=original.split('\n---\n');notes=[]
 for i,doc in enumerate(docs):
  if 'body:             |' not in doc:continue
  if name in ('split-reuse','automatic'):
   doc,changed=v.split_scalar_storage(doc);notes.append(dict(document=i,split=changed))
  if name!='baseline':
   doc,changed=v.reuse_frame_storage(doc);notes.append(dict(document=i,reused=changed))
  docs[i]=doc
 candidate=scratch/(name+'.mir');candidate.write_text('\n---\n'.join(docs))
 if name=='automatic':
  text,changed=v.automatic(candidate);candidate.write_text(text);notes.append(dict(packed=changed))
 output=scratch/(name+'.frame.mir')
 command=['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(candidate),'-o',str(output)]
 p=subprocess.run(command,stdin=subprocess.DEVNULL,capture_output=True,text=True)
 (raw/(name+'.llc.log')).write_text(p.stdout+p.stderr)
 row=dict(variant=name,input=str(source),candidate=str(candidate),rc=p.returncode,changes=notes,frames=[])
 if p.returncode==0:
  for doc in output.read_text().split('\n---\n'):
   if 'body:             |' not in doc:continue
   row['frames'].append(dict(name=re.search(r'^name: +(.*)',doc,re.M)[1],bytes=int(re.search(r'^  stackSize: +(\d+)',doc,re.M)[1])))
 records.append(row);(raw/'arm64-measurements.json').write_text(json.dumps(records,indent=2)+'\n')
 print(name,'rc',p.returncode,'frames',row['frames'],flush=True)
(raw/'measure-arm.done').write_text('done\n')
