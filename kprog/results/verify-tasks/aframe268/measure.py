import subprocess,json,time,resource
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
r=Path('/workspaces/kprog-raw/aframe268');t=Path('/var/tmp/kprog-tmp/aframe268');old=Path('/var/tmp/kprog-tmp/aframe266/snapshots/trusted_arm64.bpf.bounds.storage-28.bc');tool='/var/tmp/kprog-worktrees/kprog-aframe266/kprog/arm64/.build/optimizer-region'
commands=[('scalar',[tool,str(old),str(t/'storage29.bc'),'--scalar-late','0']),('align',[tool,str(t/'storage29.bc'),str(t/'final.bc'),'--compact-align','0']),('frames',['/var/tmp/kprog-tmp/aframe230/measure-final-frames',str(t/'final.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=65536']),('live',['/var/tmp/kprog-tmp/aframe238/segment-bound',str(t/'final.bc'),'-stop-before=regallocbasic','-regalloc=basic','-bpf-stack-size=65536'])]
rows=[]
for name,cmd in commands:
 start=time.monotonic()
 with (r/(name+'.log')).open('w') as log:
  result=subprocess.run(['taskset','-c','8-19',*cmd],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 rows.append(dict(stage=name,command=cmd,rc=result.returncode,seconds=time.monotonic()-start,log=str(r/(name+'.log'))));(r/'measurements.json').write_text(json.dumps(rows,indent=2)+'\n')
 if result.returncode:break
(r/'measurements.done').write_text('done\n')
