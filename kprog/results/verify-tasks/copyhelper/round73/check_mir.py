from pathlib import Path
import sys,json,re,subprocess
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper69/kprog')
import verifier_shaping as v
p=Path('/var/tmp/kprog-tmp/copyhelper71-diagnostic/early-affine.packed.mir')
out,changes=v.reuse_frame_storage(p.read_text())
m=Path('/var/tmp/kprog-tmp/copyhelper73/production.mir');m.write_text(out)
d=dict(changes=len(changes),splits=sum('block' in c for c in changes))
target=m.with_suffix('.frame.mir')
with Path('/workspaces/kprog-raw/copyhelper73/production-llc.log').open('w') as log:
 r=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog',str(m),'-o',str(target)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
d['exit']=r.returncode
if r.returncode==0:d['frames']=re.findall(r'stackSize:\s*(\d+)',target.read_text())
Path('/workspaces/kprog-raw/copyhelper73/production-frame.json').write_text(json.dumps(d,indent=2))
print(json.dumps(d),flush=True)
