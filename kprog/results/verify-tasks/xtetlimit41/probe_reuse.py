import json,sys,re,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xtetlimit41/kprog')
from verifier_shaping import reuse_frame_storage
r=Path('/workspaces/kprog-raw/xtetlimit41');p=Path(json.loads((r/'rematerialization.json').read_text())['output']);ss=p.read_text().split('\n---\n');changes=[]
for i,s in enumerate(ss):
 if 'body:             |' in s:ss[i],c=reuse_frame_storage(s);changes+=c
out=p.with_name('probe-reuse.mir');out.write_text('\n---\n'.join(ss));f=out.with_name('probe-reuse-frame.mir');subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(out),'-o',str(f)],check=True,stdin=subprocess.DEVNULL)
d=dict(changes=changes,frames=re.findall(r'^  stackSize: +(\d+)$',f.read_text(),re.M),output=str(out));(r/'reuse.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
