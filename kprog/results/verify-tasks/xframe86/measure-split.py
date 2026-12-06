import gzip,json,sys,time,subprocess
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe86/split');s=Path('/var/tmp/kprog-tmp/xframe86/split');r.mkdir(exist_ok=True);s.mkdir(exist_ok=True);w=Path('/var/tmp/kprog-worktrees/kprog-xframe86')
sys.path.insert(0,str(w/'kprog'));import verifier_shaping as v
start=time.time();source=Path('/workspaces/kprog-raw/xframe75/mir/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j/trusted_x86.bpf.before.mir.gz')
text=gzip.open(source,'rt').read();before=s/'input.mir';before.write_text(text);del text
notes=[];text,packing=v.automatic(before,notes,comparison_spills=True)
(s/'candidate.packed.mir').write_text(text);del text
(r/'normalizations.json').write_text(json.dumps(notes,indent=2)+'\n')
comparisons=[c for n in notes for c in n.get('comparison_spills',[])]
print('comparison lifetimes',len(comparisons),'elapsed',time.time()-start,flush=True)
with (r/'layout.log').open('w') as log:p=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(s/'candidate.packed.mir'),'-o',str(s/'candidate.layout.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
import re
report=dict(request='post-0s9h2j',layout_exit=p.returncode,comparison_lifetimes=len(comparisons),seconds=time.time()-start)
if not p.returncode:
 frames=[int(m[1]) for l in (s/'candidate.layout.mir').open() if (m:=re.match(r'  stackSize: +(\d+)',l))];report.update(frames=frames,rounded_chain=sum((x+31)//32*32 for x in frames))
(r/'measurement.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
