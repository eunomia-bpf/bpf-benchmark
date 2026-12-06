import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe247'); T=Path('/var/tmp/kprog-tmp/aframe247')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
stages=[('build',['bash',str(R/'build.sh')]),('tests',['python3','/var/tmp/kprog-worktrees/kprog-aframe247/kprog/arm64/test_optimizer_region.py',str(T/'optimizer-region'),str(T/'tests3'),str(R/'tests3.json')]),('repack',[str(T/'optimizer-region'),'/var/tmp/kprog-tmp/aframe245/peak3-compact.bc',str(T/'merged2.bc'),'--repack','0']),('schedule',[str(T/'optimizer-region'),str(T/'merged2.bc'),str(T/'merged2-scheduled.bc'),'--schedule','0']),('promote',['opt-18','-passes=function(sroa,simplifycfg,dce),globaldce',str(T/'merged2-scheduled.bc'),'-o',str(T/'merged2-compact.bc')]),('verify',['opt-18','-passes=verify',str(T/'merged2-compact.bc'),'-disable-output']),('frames',['/var/tmp/kprog-tmp/aframe230/measure-final-frames',str(T/'merged2-compact.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=4096']),('live',['/var/tmp/kprog-tmp/aframe238/segment-bound',str(T/'merged2-compact.bc'),'-stop-before=regallocbasic','-regalloc=basic','-bpf-stack-size=4096'])]
rows=[]
for name,cmd in stages:
 t=time.monotonic()
 with (R/('merged2-'+name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  (R/'merged2-active.json').write_text(json.dumps(dict(driver_pid=os.getpid(),pid=p.pid,stage=name,started=time.time(),command=cmd),indent=2)+'\n')
  _,status,u=os.wait4(p.pid,0)
 rows.append(dict(stage=name,returncode=os.waitstatus_to_exitcode(status),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd))
 (R/'merged2-stages.json').write_text(json.dumps(rows,indent=2)+'\n')
 if rows[-1]['returncode']:break
 if name=='schedule' and 'early capture stores=0 late capture uses=0' in (R/('merged2-'+name+'.log')).read_text():break
(R/'merged2-done').write_text('done\n')
