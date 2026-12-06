import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe225');T=Path('/var/tmp/kprog-tmp/aframe225')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
cmd=[str(T/'measure-frames'),'/workspaces/kprog-raw/aframe222/trusted_arm64.bpf.bounds.bc','-stop-before=prologepilog','-regalloc=basic','-bpf-stack-size=4096']
start=time.monotonic()
with (R/'full-basic-frames.log').open('w') as log:
 p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 (R/'full-basic-start.json').write_text(json.dumps(dict(driver_pid=os.getpid(),compiler_pid=p.pid,command=cmd,started=time.time(),stage='IR-to-pre-frame diagnostic without MIR serialization; input IR kept unchanged; no extra O2 pipeline'),indent=2)+'\n')
 _,s,u=os.wait4(p.pid,0)
(R/'full-basic-frames.json').write_text(json.dumps(dict(returncode=os.waitstatus_to_exitcode(s),seconds=time.monotonic()-start,peak_rss_kib=u.ru_maxrss,command=cmd),indent=2)+'\n')
