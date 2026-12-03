import sys,time,json,subprocess,re
from pathlib import Path
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-allctime4/kprog')
from verifier_shaping import compact_mir_debug
raw=Path('/workspaces/kprog-raw/allctime4'); tmp=Path('/var/tmp/kprog-tmp/allctime4')
src=Path('/var/tmp/kprog-tmp/allctime/post-7d0EC6.ordered.mir'); dst=tmp/'post-7d0EC6.compact.mir'; t=time.monotonic()
s=src.read_text(); result=compact_mir_debug(s); dst.write_text(result)
rec={'input':str(src),'output':str(dst),'seconds':time.monotonic()-t,'bytes_before':len(s),'bytes_after':len(result),'nodes_before':len(re.findall(r'^  !\d+ =',s,re.M)),'nodes_after':len(re.findall(r'^  !\d+ =',result,re.M))}
(raw/'compact.json').write_text(json.dumps(rec,indent=2))
t=time.monotonic()
cmd=['taskset','-c','18','llc-18','-O2','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-basic-block-sections=labels','-start-before=prologepilog','-filetype=obj',str(dst),'-o',str(tmp/'post-7d0EC6.o')]
with (raw/'llc.log').open('w') as log: p=subprocess.run(cmd,stdout=log,stderr=log,stdin=subprocess.DEVNULL)
(raw/'emit.json').write_text(json.dumps({'command':cmd,'rc':p.returncode,'seconds':time.monotonic()-t},indent=2))
