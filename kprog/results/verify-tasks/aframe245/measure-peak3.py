import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe245'); T=Path('/var/tmp/kprog-tmp/aframe245')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
stages=[('peak3-tests',['python3','/var/tmp/kprog-worktrees/kprog-aframe245/kprog/arm64/test_optimizer_region.py',str(T/'optimizer-region-peak3'),str(T/'peak3-tests'),str(R/'peak3-tests.json')]),('peak3-reshape',[str(T/'optimizer-region-peak3'),str(T/'compact.bc'),str(T/'peak3-snapshots.bc'),'--reshape-at','do.body784364.i.i.i']),('peak3-promote',['opt-18','-passes=function(sroa,simplifycfg),globaldce',str(T/'peak3-snapshots.bc'),'-o',str(T/'peak3-compact.bc')]),('peak3-verify',['opt-18','-passes=verify',str(T/'peak3-compact.bc'),'-disable-output']),('peak3-frames',['/var/tmp/kprog-tmp/aframe230/measure-final-frames',str(T/'peak3-compact.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=4096']),('peak3-live',['/var/tmp/kprog-tmp/aframe238/segment-bound',str(T/'peak3-compact.bc'),'-stop-before=regallocbasic','-regalloc=basic','-bpf-stack-size=4096'])]
rows=[]
for name,cmd in stages:
 t=time.monotonic()
 with (R/(name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  (R/'peak3-active.json').write_text(json.dumps(dict(driver_pid=os.getpid(),pid=p.pid,stage=name,started=time.time(),command=cmd),indent=2)+'\n')
  _,status,u=os.wait4(p.pid,0)
 rows.append(dict(stage=name,returncode=os.waitstatus_to_exitcode(status),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd))
 (R/'peak3-stages.json').write_text(json.dumps(rows,indent=2)+'\n')
 if rows[-1]['returncode']:break
(R/'peak3-done').write_text('done\n')
