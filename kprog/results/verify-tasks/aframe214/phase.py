#!/usr/bin/python3
from pathlib import Path
import os,sys,subprocess,json,time,resource
args=sys.argv[1:];raw=Path('/workspaces/kprog-raw/aframe214');tmp=Path('/var/tmp/kprog-tmp/aframe214')
optimizer=Path(sys.argv[0]).name=='opt-18'
phase='optimization' if optimizer else 'frontend' if '-emit-llvm' in args else 'preprocessing'
command=['/usr/bin/opt-18' if optimizer else '/var/tmp/kprog-worktrees/kprog-aframe214/kprog/stock-path/bin/clang',*args]
(raw/(phase+'-candidate.args.json')).write_text(json.dumps(command)+'\n');start=time.monotonic()
p=subprocess.run(command,stdin=subprocess.DEVNULL)
(raw/(phase+'-candidate.json')).write_text(json.dumps(dict(returncode=p.returncode,seconds=time.monotonic()-start,peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))+'\n')
if p.returncode==0 and phase=='frontend':
 os.link(args[args.index('-o')+1],tmp/'candidate.bc')
 with (raw/'candidate-allocations-driver.log').open('w') as log:
  q=subprocess.Popen(['setsid','nohup','python3',str(raw/'candidate-allocations.py')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 (raw/'candidate-allocations.pid').write_text(str(q.pid)+'\n')
sys.exit(p.returncode if p.returncode>=0 else 128-p.returncode)
