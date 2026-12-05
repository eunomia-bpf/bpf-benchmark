from pathlib import Path
import sys,json,time,subprocess
ROOT=Path('/var/tmp/kprog-worktrees/kprog-xframe56');sys.path.insert(0,str(ROOT/'kprog'))
from verifier_shaping import rematerialize_fixed_spill_addresses
R=Path('/workspaces/kprog-raw/xframe56');S=Path('/var/tmp/kprog-tmp/xframe56')
source=Path('/var/tmp/kprog-tmp/xframe54/post-MtIuQx-candidate/trusted_x86.bpf.packed.mir')
start=time.monotonic();docs=source.read_text().split('\n---\n');changes=[]
for i,doc in enumerate(docs):
 if 'body:             |' in doc:
  docs[i],records=rematerialize_fixed_spill_addresses(doc);changes.extend(records)
mir=S/'isolated.packed.mir';mir.write_text('\n---\n'.join(docs))
with (R/'isolated-llc.log').open('w') as log:
 p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-filetype=obj',str(mir),'-o',str(R/'isolated.bpf.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
record=dict(exit=p.returncode,seconds=round(time.monotonic()-start,1),source=str(source),source_commit='009b179f8ff6f905ee3d702bbec685a23356ceff',lowering_commit='7121696fd1ff3491f099a004a2d312232c0d061d',changes=changes)
(R/'isolated.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))
