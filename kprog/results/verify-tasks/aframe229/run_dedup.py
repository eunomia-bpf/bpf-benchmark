import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe229');T=Path('/var/tmp/kprog-tmp/aframe229')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
stages=[('forward',[str(T/'optimizer-region'),'/var/tmp/kprog-tmp/aframe228/compact-v2.bc',str(T/'dedup-forward.bc'),'--repack','0']),('promote',['opt-18','-passes=function(sroa,simplifycfg),globaldce',str(T/'dedup-forward.bc'),'-o',str(T/'dedup-compact.bc')]),('verify',['opt-18','-passes=verify',str(T/'dedup-compact.bc'),'-disable-output']),('inventory',[str(T/'inspect'),str(T/'dedup-compact.bc')]),('frames',[str(T/'measure-final-frames'),str(T/'dedup-compact.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=4096'])]
rows=[]
for name,cmd in stages:
 t=time.monotonic()
 with (R/('dedup-'+name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  (R/'dedup-active.json').write_text(json.dumps(dict(driver_pid=os.getpid(),pid=p.pid,stage=name,started=time.time(),command=cmd),indent=2)+'\n')
  _,s,u=os.wait4(p.pid,0)
 rows.append(dict(stage=name,returncode=os.waitstatus_to_exitcode(s),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd))
 (R/'dedup-stages.json').write_text(json.dumps(rows,indent=2)+'\n')
 if rows[-1]['returncode']:break
(R/'dedup-done').write_text('done\n')
