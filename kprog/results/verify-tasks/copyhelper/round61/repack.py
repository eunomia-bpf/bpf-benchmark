import sys,json,re,subprocess
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-copyhelper61/kprog');import verifier_shaping as v
tmp=Path('/var/tmp/kprog-tmp/copyhelper61');raw=Path('/workspaces/kprog-raw/copyhelper61')
text,changes=v.automatic(tmp/'offset.mir');source=tmp/'offset-repacked.mir';source.write_text(text)
with (raw/'offset-repacked.lower.log').open('w') as log:
 p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-verify-machineinstrs','-start-before=prologepilog','-stop-after=prologepilog',str(source),'-o',str(tmp/'offset-repacked.frame.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
row=dict(exit_status=p.returncode,frames=[] if p.returncode else list(map(int,re.findall(r'stackSize:\s*(\d+)',(tmp/'offset-repacked.frame.mir').read_text()))),passes=[sorted(c.keys()) for c in changes])
raw.joinpath('offset-repacked-result.json').write_text(json.dumps(row,indent=2));print(json.dumps(row),flush=True)
