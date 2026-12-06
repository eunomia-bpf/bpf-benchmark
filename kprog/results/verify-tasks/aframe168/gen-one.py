from pathlib import Path
import sys,subprocess,resource,time,json
r=Path('/workspaces/kprog-raw/aframe168');n=int(sys.argv[1]);resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0));t=time.monotonic()
with (r/('generation-%d.log'%n)).open('w') as f:
 p=subprocess.run(['timeout','--signal=TERM','--kill-after=15s','1200s','taskset','-c','8-19','python3','kprog/verify/gen.py',str(r/('request-%d.tsv'%n)),str(r/'gen'),'/var/tmp/kprog-tmp/aframe168/build','1'],cwd='/var/tmp/kprog-worktrees/kprog-aframe168',stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
(r/('generation-%d.resource.json'%n)).write_text(json.dumps(dict(returncode=p.returncode,seconds=time.monotonic()-t,maximum_child_resident_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,address_space_limit_kib=6291456),indent=2)+'\n');(r/('generation-%d.rc'%n)).write_text(str(p.returncode)+'\n')
