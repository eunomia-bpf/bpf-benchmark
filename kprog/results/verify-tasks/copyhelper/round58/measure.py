import sys,json,re,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper58/kprog')
import verifier_shaping as v
from webs import split_webs
raw=Path('/workspaces/kprog-raw/copyhelper58');scratch=Path('/var/tmp/kprog-tmp/copyhelper58');scratch.mkdir(parents=True,exist_ok=True)
source=Path('/var/tmp/kprog-tmp/copyhelper56/rLjXt6/trusted_arm64.bpf.ordered.mir')
docs=source.read_text().split('\n---\n');notes=[]
for i,doc in enumerate(docs):
 if 'body:             |' not in doc:continue
 doc,changed=split_webs(doc,v);notes.append(dict(document=i,webs=changed))
 doc,changed=v.split_scalar_storage(doc);notes[-1]['widths']=changed
 doc,narrowed=v.narrow_scalar_storage(doc);notes[-1]['narrowed']=narrowed
 doc,changed=v.reuse_frame_storage(doc);notes[-1]['reused']=len(changed)
 docs[i]=doc
candidate=scratch/'webs.mir';candidate.write_text('\n---\n'.join(docs))
text,changed=v.automatic(candidate);candidate.write_text(text)
output=scratch/'webs.frame.mir'
p=subprocess.run(['llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(candidate),'-o',str(output)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
(raw/'webs.llc.log').write_text(p.stdout+p.stderr)
result=dict(rc=p.returncode,source=str(source),notes=notes,frames=[])
if p.returncode==0:
 for d in output.read_text().split('\n---\n'):
  if 'body:             |' in d:result['frames'].append(dict(name=re.search(r'^name: +(.*)',d,re.M)[1],bytes=int(re.search(r'^  stackSize: +(\d+)',d,re.M)[1])))
(raw/'webs.json').write_text(json.dumps(result,indent=2)+'\n');print('webs',p.returncode,result['frames'])
