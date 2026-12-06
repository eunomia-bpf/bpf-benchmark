import json,re,time,subprocess,resource,os
from pathlib import Path
r=Path('/workspaces/kprog-raw/xframe100');s=Path('/var/tmp/kprog-tmp/xframe100');w=Path('/var/tmp/kprog-worktrees/kprog-xframe100')
t=time.time()
full=Path('/var/tmp/kprog-tmp/xframe98/candidate.packed.mir').read_text().split('\n---\n')
full[1]=Path('/var/tmp/kprog-tmp/xframe99/candidate.packed.mir').read_text()
p=s/'complete.packed.mir';p.write_text('\n---\n'.join(full));del full
with (r/'layout.log').open('w') as log:
 q=subprocess.run(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',str(p),'-o',str(s/'candidate.layout.mir')],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
a=dict(request='post-0s9h2j',candidate='d9b2b0bcf0',restored_commit=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip(),pid=os.getpid(),layout_exit=q.returncode,seconds=time.time()-t,max_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
if not q.returncode:
 frames=[int(m[1]) for line in (s/'candidate.layout.mir').open() if (m:=re.match(r'  stackSize: +(\d+)',line))];a.update(frames=frames,rounded_chain=sum((n+31)//32*32 for n in frames))
(r/'measurement.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a),flush=True)
