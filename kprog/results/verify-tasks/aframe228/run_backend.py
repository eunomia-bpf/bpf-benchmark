import json,os,resource,subprocess,time
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe228');T=Path('/var/tmp/kprog-tmp/aframe228')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
cmd=[str(T/'measure-final-frames'),str(T/'compact-v2.bc'),'-stop-after=prologepilog','-regalloc=basic','-bpf-stack-size=4096']
t=time.monotonic()
with (R/'compact-basic-final-frames.log').open('w') as log:
 p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 (R/'backend-start.json').write_text(json.dumps(dict(driver_pid=os.getpid(),compiler_pid=p.pid,command=cmd,started=time.time(),input='reconstructed and compacted typed IR; no repeated O2 pipeline or MIR serialization; compiler frame diagnostic; standard checker unchanged'),indent=2)+'\n')
 _,s,u=os.wait4(p.pid,0)
(R/'compact-basic-final-frames.json').write_text(json.dumps(dict(returncode=os.waitstatus_to_exitcode(s),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd),indent=2)+'\n')
