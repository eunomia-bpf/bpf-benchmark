import json,re,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xsweeprest10/kprog')
import verifier_shaping as v
from call_result_registers import retain_call_results
raw=Path('/workspaces/kprog-raw/xsweeprest10');scratch=Path('/var/tmp/kprog-tmp/xsweeprest10')
text=Path('/var/tmp/kprog-tmp/xsweeprest7/retained-intermediates/trusted_x86.bpf.packed.mir').read_text()
documents=text.split('\n---\n');index=next(i for i,d in enumerate(documents) if 'body:             |' in d)
report=[]
for label,slot in [('split662',662),('split682',682),('retained',None)]:
 start=time.time()
 if slot is not None:documents[index],changes=v.split_word_lifetime_webs(documents[index],selected_slots=[slot])
 else:documents[index],changes=retain_call_results(documents[index],v.machine_blocks,v.register_effects)
 stage=scratch/'stage.mir';out=scratch/'stage-frame.mir'
 measured=list(documents)
 measured[index],reused=v.reuse_frame_storage(measured[index])
 stage.write_text('\n---\n'.join(measured))
 command=['taskset','-c','8-19','llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(stage),'-o',str(out)]
 with (raw/(label+'.log')).open('w') as log:r=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 frames=list(map(int,re.findall(r'^  stackSize: +(\d+)$',out.read_text(),re.M))) if out.exists() else []
 selected=[c for c in changes if c.get('block') in [25,26]]
 result=dict(stage=label,frames=frames,exit=r.returncode,changes=changes,selected_reload_changes=selected,seconds=time.time()-start)
 report.append(result);(raw/'packed-split-measurements.json').write_text(json.dumps(report,indent=2));print(label,'frames',frames,'changes',len(changes),'selected',selected,flush=True)
 if out.exists():out.unlink()
