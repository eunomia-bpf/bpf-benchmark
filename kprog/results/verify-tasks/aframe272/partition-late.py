import resource,subprocess,json,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
r=Path('/workspaces/kprog-raw/aframe272');t=Path('/var/tmp/kprog-tmp/aframe272');c='/var/tmp/kprog-worktrees/kprog-aframe272/kprog/arm64/.build/optimizer-region'
rows=[]
commands=[('late',[c,'/var/tmp/kprog-tmp/aframe272/partition6.bc',str(t/'partition-late.bc'),'--snapshot-late','0']),('project',[c,str(t/'partition-late.bc'),str(t/'partition-late-final.bc'),'--scalar-late','0']),('frames',['/var/tmp/kprog-tmp/aframe230/measure-final-frames',str(t/'partition-late-final.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=65536']),('live',['/var/tmp/kprog-tmp/aframe238/segment-bound',str(t/'partition-late-final.bc'),'-stop-before=regallocbasic','-regalloc=basic','-bpf-stack-size=65536'])]
for name,cmd in commands:
 start=time.monotonic()
 with (r/('partition-late-'+name+'.log')).open('w') as f:p=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=f)
 rows.append(dict(stage=name,command=cmd,rc=p.returncode,seconds=time.monotonic()-start));(r/'partition-late-stages.json').write_text(json.dumps(rows,indent=2))
 if p.returncode:break
(r/'partition-late.done').write_text('done')
