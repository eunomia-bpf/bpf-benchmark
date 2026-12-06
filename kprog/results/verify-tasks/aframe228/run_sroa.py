import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe228');T=Path('/var/tmp/kprog-tmp/aframe228')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
cmd=['opt-18','-passes=function(sroa,simplifycfg),globaldce','/var/tmp/kprog-tmp/aframe224/entry.bc','-o',str(T/'entry-sroa.bc')]
t=time.monotonic()
with (R/'entry-sroa.log').open('w') as log:
 p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 (R/'entry-sroa-start.json').write_text(json.dumps(dict(driver=os.getpid(),compiler=p.pid,command=cmd,started=time.time()),indent=2)+'\n')
 _,s,u=os.wait4(p.pid,0)
(R/'entry-sroa.json').write_text(json.dumps(dict(returncode=os.waitstatus_to_exitcode(s),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd),indent=2)+'\n')
