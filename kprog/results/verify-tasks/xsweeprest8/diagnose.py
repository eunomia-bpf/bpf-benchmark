import sys,json,time
from pathlib import Path
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-xsweeprest8/kprog")
import verifier_shaping as v
s=Path("/var/tmp/kprog-tmp/xsweeprest7/retained-intermediates/trusted_x86.bpf.packed.mir").read_text()
d=next(d for d in s.split("\n---\n") if "body:             |" in d)
t=time.time()
r,c=v.rematerialize_frame_values(d,lifetimes=True)
Path("/workspaces/kprog-raw/xsweeprest8/reconstruction-diagnostic.json").write_text(json.dumps(dict(seconds=time.time()-t,changes=c),indent=2))
print(len(c),time.time()-t,flush=True)
