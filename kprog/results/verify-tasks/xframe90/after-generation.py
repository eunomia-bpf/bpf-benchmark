import gzip,hashlib,json,re,subprocess,sys,time
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe90');scratch=Path('/var/tmp/kprog-tmp/xframe90/generated');scratch.mkdir(exist_ok=True);start=time.time()
key='x86_kvm_corpus_20261201_164031_677736-post-0s9h2j'
old=Path('/workspaces/kprog-raw/xframe73/gen')/key/'trusted_x86.bpf.o';new=r/'gen'/key/'trusted_x86.bpf.o'
comparison=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(new)],stdin=subprocess.DEVNULL,capture_output=True,text=True)
(r/'bsame.log').write_text(comparison.stdout+comparison.stderr)
report=dict(request='post-0s9h2j',comparison_exit=comparison.returncode,comparison=comparison.stdout.strip(),new_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),checker_loads=0)
p=r/'mir'/key/'trusted_x86.bpf.packed.mir.gz'
source=scratch/'candidate.packed.mir'
with gzip.open(p,'rb') as src,source.open('wb') as dst:
 import shutil
 shutil.copyfileobj(src,dst)
layout=scratch/'candidate.layout.mir'
with (r/'generated-layout.log').open('w') as log:
 q=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(source),'-o',str(layout)],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
report['layout_exit']=q.returncode
if q.returncode==0:
 with layout.open() as f:frames=[int(m[1]) for l in f if (m:=re.match(r'  stackSize: +(\d+)',l))]
 report.update(frames=frames,rounded_frames=[(x+31)//32*32 for x in frames],rounded_chain=sum((x+31)//32*32 for x in frames))
 report['load_eligible']=report['rounded_chain']<=512
report['seconds']=time.time()-start
(r/'generated-measurement.json').write_text(json.dumps(report,indent=2)+'\n')
(r/'measurement.finished').write_text('complete\n')
print(json.dumps(report))
