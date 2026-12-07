from pathlib import Path
import sys,subprocess,json,re
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist6/kprog')
from split_widths import split_width_lifetimes
from verifier_shaping import automatic,reuse_frame_storage
raw=Path('/workspaces/kprog-raw/vfhist6');scratch=Path('/var/tmp/kprog-tmp/vfhist6');p=next(scratch.rglob('*.packed.mir'))
docs=p.read_text().split('\n---\n');changes=[]
for i,d in enumerate(docs):
 if 'body:             |' not in d:continue
 d,c=split_width_lifetimes(d);d,reused=reuse_frame_storage(d);changes.append(dict(document=i,splits=c,reused=reused));docs[i]=d
q=scratch/'reused.mir';q.write_text('\n---\n'.join(docs));packed,c=automatic(q);changes.append(dict(packing=c));q=scratch/'reused-packed.mir';q.write_text(packed)
f=scratch/'reused.frame.mir'
subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(q),'-o',str(f)],stdin=subprocess.DEVNULL,check=True)
frames=list(map(int,re.findall(r'^  stackSize: +(\d+)',f.read_text(),re.M)));result=dict(changes=changes,frames=frames)
(raw/'reused-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(splits=changes[:2],frames=frames))[:1800])
