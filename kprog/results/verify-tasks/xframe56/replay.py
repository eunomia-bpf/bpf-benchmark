from pathlib import Path
import sys,json,time,subprocess
ROOT=Path('/var/tmp/kprog-worktrees/kprog-xframe56');sys.path.insert(0,str(ROOT/'kprog'))
from verifier_shaping import automatic,compact_mir_debug
R=Path('/workspaces/kprog-raw/xframe56');S=Path('/var/tmp/kprog-tmp/xframe56')
source=Path('/var/tmp/kprog-tmp/xframe54/post-MtIuQx-candidate/trusted_x86.bpf.before.mir')
start=time.monotonic();normal=[]
shaped,changes=automatic(source,normal)
mir=S/'trusted_x86.bpf.packed.mir';mir.write_text(compact_mir_debug(shaped))
(R/'replay-lowering.json').write_text(json.dumps(dict(normalizations=normal,changes=changes),indent=2))
with (R/'llc.log').open('w') as log:
 p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-filetype=obj',str(mir),'-o',str(R/'trusted_x86.bpf.o')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
record=dict(exit=p.returncode,seconds=round(time.monotonic()-start,1),source=str(source),source_commit='009b179f8ff6f905ee3d702bbec685a23356ceff',lowering_commit=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),scope='Compiler suffix replay from retained machine input; fresh frontend generation remains separate.')
(R/'replay.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))
