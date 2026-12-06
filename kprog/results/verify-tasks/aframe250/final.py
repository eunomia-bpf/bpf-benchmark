import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe250'); T=Path('/var/tmp/kprog-tmp/aframe250')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
stages=[('build',['bash',str(R/'build.sh')]),('tests',['python3','/var/tmp/kprog-worktrees/kprog-aframe250/kprog/arm64/test_optimizer_region.py',str(T/'optimizer-region'),str(T/'tests-final'),str(R/'tests-final.json')])]
rows=[]
for name,cmd in stages:
 t=time.monotonic()
 with (R/('final-'+name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
  (R/'final-active.json').write_text(json.dumps(dict(driver_pid=os.getpid(),pid=p.pid,stage=name,started=time.time(),command=cmd),indent=2)+'\n')
  _,status,u=os.wait4(p.pid,0)
 rows.append(dict(stage=name,returncode=os.waitstatus_to_exitcode(status),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd))
 (R/'final-stages.json').write_text(json.dumps(rows,indent=2)+'\n')
 if rows[-1]['returncode']:break
(R/'final-done').write_text('done\n')
