import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe247'); T=Path('/var/tmp/kprog-tmp/aframe247')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
stages=[('tests',['python3','/var/tmp/kprog-worktrees/kprog-aframe247/kprog/arm64/test_optimizer_region.py',str(T/'optimizer-region'),str(T/'tests2'),str(R/'tests2.json')]),('repack',[str(T/'optimizer-region'),'/var/tmp/kprog-tmp/aframe245/peak3-compact.bc',str(T/'merged.bc'),'--repack','0']),('schedule',[str(T/'optimizer-region'),str(T/'merged.bc'),str(T/'merged-scheduled.bc'),'--schedule','0']),('promote',['opt-18','-passes=function(sroa,simplifycfg,dce),globaldce',str(T/'merged-scheduled.bc'),'-o',str(T/'merged-compact.bc')]),('verify',['opt-18','-passes=verify',str(T/'merged-compact.bc'),'-disable-output']),('frames',['/var/tmp/kprog-tmp/aframe230/measure-final-frames',str(T/'merged-compact.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=4096']),('live',['/var/tmp/kprog-tmp/aframe238/segment-bound',str(T/'merged-compact.bc'),'-stop-before=regallocbasic','-regalloc=basic','-bpf-stack-size=4096'])]
rows=[]
for name,cmd in stages:
 t=time.monotonic()
 with (R/('merged-'+name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  (R/'merged-active.json').write_text(json.dumps(dict(driver_pid=os.getpid(),pid=p.pid,stage=name,started=time.time(),command=cmd),indent=2)+'\n')
  _,status,u=os.wait4(p.pid,0)
 rows.append(dict(stage=name,returncode=os.waitstatus_to_exitcode(status),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd))
 (R/'merged-stages.json').write_text(json.dumps(rows,indent=2)+'\n')
 if rows[-1]['returncode']:break
(R/'merged-done').write_text('done\n')
