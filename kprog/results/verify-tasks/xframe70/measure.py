import sys,gzip,json,subprocess,time,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-xframe70/kprog')
import verifier_shaping as v
root=Path('/workspaces/kprog-raw/xframe70');scratch=Path('/var/tmp/kprog-tmp/xframe70');start=time.time()
p=next(Path('/workspaces/kprog-raw/xframe67/mir').glob('*/*.before.mir.gz'))
with gzip.open(p,'rt') as f:before=f.read()
source=scratch/'retained.before.mir';source.write_text(before);del before
normalizations=[]
text,packing=v.automatic(source,normalizations,comparison_spills=True)
source=scratch/'candidate.packed.mir';source.write_text(text);del text
(root/'comparison-normalizations.json').write_text(json.dumps(normalizations,indent=2)+'\n')
(root/'packing.json').write_text(json.dumps(packing,indent=2)+'\n')
command=['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(source),'-o',str(scratch/'candidate.layout.mir')]
with (root/'layout.log').open('w') as log:q=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
(root/'layout.exit').write_text(str(q.returncode)+'\n')
if q.returncode:raise SystemExit(q.returncode)
with (scratch/'candidate.layout.mir').open() as f:frames=[int(m[1]) for l in f if (m:=re.match(r'  stackSize: +(\d+)',l))]
report=dict(frames=frames,rounded=[(n+31)//32*32 for n in frames],seconds=time.time()-start,rematerialized=[a for record in normalizations for a in record.get('comparison_spills',[])])
(root/'measurement.json').write_text(json.dumps(report,indent=2)+'\n')
(root/'measurement.finished').write_text('complete\n')
print(dict(frames=frames,seconds=report['seconds'],rematerialized=len(report['rematerialized'])))
