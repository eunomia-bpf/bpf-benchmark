import os, sys, time, json, resource, subprocess
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe224');T=Path('/var/tmp/kprog-tmp/aframe224')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024)); resource.setrlimit(resource.RLIMIT_CORE,(0,0))
case=sys.argv[1]; allocator=sys.argv[2]
name='trusted_arm64_arm64_sim_xdp'+('.native_region' if case=='helper' else '')
def run(cmd,label):
 start=time.monotonic(); log=R/(label+'.log')
 with log.open('w') as f:
  p=subprocess.Popen(list(map(str,cmd)),stdin=subprocess.DEVNULL,stdout=f,stderr=f)
  _,status,usage=os.wait4(p.pid,0)
 rec=dict(command=list(map(str,cmd)),returncode=os.waitstatus_to_exitcode(status),seconds=time.monotonic()-start,peak_rss_kib=usage.ru_maxrss,pid=p.pid)
 (R/(label+'.json')).write_text(json.dumps(rec,indent=2)+'\n')
 return rec['returncode']
label=case+'-'+allocator
src=T/(case+'.bc')
if allocator=='basic':
 rc=run(['/usr/lib/llvm-18/bin/llvm-extract','--func='+name,'/workspaces/kprog-raw/aframe222/trusted_arm64.bpf.bounds.bc','-o',src],case+'-extract')
 if rc:sys.exit(rc)
 (T/(case+'.ready')).write_text('ready\n')
else:
 # This worker starts only after extraction is complete.
 if not (T/(case+'.ready')).exists(): raise RuntimeError('extraction not complete')
base=json.loads(Path('/workspaces/kprog-raw/aframe221/backend-3.json').read_text())['command']
base[base.index('-c')+1]=str(src)
base[base.index('-o')+1]=str(T/(label+'.mir'))
# Header search paths do not participate when reading bitcode.
base=[a.replace('kprog-aframe221','kprog-aframe224') for a in base]
base+=['-mllvm','-regalloc='+allocator]
(R/(label+'-start.json')).write_text(json.dumps(dict(pid=os.getpid(),started=time.time(),command=base))+'\n')
sys.exit(run(base,label))
