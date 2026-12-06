import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe250'); T=Path('/var/tmp/kprog-tmp/aframe250')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
stages=[('reshape',[str(T/'optimizer-region'),str(T/'repacked-compact.bc'),str(T/'recut.bc'),'--reshape-at','do.body885908.i.i.i']),('repack',[str(T/'optimizer-region'),str(T/'recut.bc'),str(T/'recut-repacked.bc'),'--repack','0']),('schedule',[str(T/'optimizer-region'),str(T/'recut-repacked.bc'),str(T/'recut-scheduled.bc'),'--schedule','0']),('promote',['opt-18','-passes=function(sroa,simplifycfg,dce),globaldce',str(T/'recut-scheduled.bc'),'-o',str(T/'recut-compact.bc')]),('verify',['opt-18','-passes=verify',str(T/'recut-compact.bc'),'-disable-output']),('frames',['/var/tmp/kprog-tmp/aframe230/measure-final-frames',str(T/'recut-compact.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=4096']),('live',['/var/tmp/kprog-tmp/aframe238/segment-bound',str(T/'recut-compact.bc'),'-stop-before=regallocbasic','-regalloc=basic','-bpf-stack-size=4096'])]
rows=[]
for name,cmd in stages:
 t=time.monotonic()
 with (R/('recut3-'+name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  (R/'recut3-active.json').write_text(json.dumps(dict(driver_pid=os.getpid(),pid=p.pid,stage=name,started=time.time(),command=cmd),indent=2)+'\n')
  _,status,u=os.wait4(p.pid,0)
 rows.append(dict(stage=name,returncode=os.waitstatus_to_exitcode(status),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd))
 (R/'recut3-stages.json').write_text(json.dumps(rows,indent=2)+'\n')
 if rows[-1]['returncode']:break
(R/'recut3-done').write_text('done\n')
