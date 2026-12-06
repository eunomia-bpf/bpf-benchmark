import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe225');T=Path('/var/tmp/kprog-tmp/aframe225')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
cmd=['/var/tmp/kprog-worktrees/kprog-aframe225/kprog/arm64/.build/optimizer-region','/workspaces/kprog-raw/aframe222/trusted_arm64.bpf.bounds.bc',str(T/'backend-regions.bc'),'--auto','900000']
start=time.monotonic()
with (R/'backend-regions.log').open('w') as log:
 p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 (R/'backend-regions-start.json').write_text(json.dumps(dict(driver_pid=os.getpid(),compiler_pid=p.pid,command=cmd,started=time.time(),stage='backend-region eligibility diagnostic; extra helpers are not a production layout'),indent=2)+'\n')
 _,s,u=os.wait4(p.pid,0)
rc=os.waitstatus_to_exitcode(s)
(R/'backend-regions.json').write_text(json.dumps(dict(returncode=rc,seconds=time.monotonic()-start,peak_rss_kib=u.ru_maxrss,command=cmd),indent=2)+'\n')
if rc==0:
 with (R/'backend-region-inventory.json').open('w') as out:
  subprocess.run([str(T/'count-names'),str(T/'backend-regions.bc')],stdin=subprocess.DEVNULL,stdout=out,check=True)
