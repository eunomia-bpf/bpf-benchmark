from pathlib import Path
import sys,json,subprocess,re
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-vfhist6/kprog')
from weighted import reuse_frame_storage
scratch=Path('/var/tmp/kprog-tmp/vfhist6');raw=Path('/workspaces/kprog-raw/vfhist6');docs=(scratch/'split.mir').read_text().split('\n---\n');records=[]
for i,d in enumerate(docs):
 if 'body:             |' in d:docs[i],c=reuse_frame_storage(d);records.append(dict(document=i,mapping=c))
p=scratch/'optimized.mir';p.write_text('\n---\n'.join(docs));f=scratch/'optimized.frame.mir'
subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(f)],stdin=subprocess.DEVNULL,check=True)
frames=list(map(int,re.findall(r'^  stackSize: +(\d+)',f.read_text(),re.M)));(raw/'optimized-result.json').write_text(json.dumps(dict(frames=frames,records=records),indent=2)+'\n');print(json.dumps(dict(frames=frames)))
