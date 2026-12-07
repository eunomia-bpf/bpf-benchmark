import subprocess,resource,json,concurrent.futures,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
r=Path('/workspaces/kprog-raw/aframe272');s='/var/tmp/kprog-tmp/aframe272/partition6.bc'
def run(allocator):
 start=time.monotonic()
 with (r/(allocator+'-frames.log')).open('w') as log:p=subprocess.run(['/var/tmp/kprog-tmp/aframe230/measure-final-frames',s,'-stop-after=prologepilog','-regalloc='+allocator,'-bpf-stack-size=65536'],stdin=subprocess.DEVNULL,stdout=log,stderr=log)
 (r/(allocator+'-result.json')).write_text(json.dumps(dict(rc=p.returncode,seconds=time.monotonic()-start)))
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,['greedy','fast']))
(r/'allocators.done').write_text('done')
