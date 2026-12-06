#!/usr/bin/env python3
import json,os,resource,subprocess,sys,time
from pathlib import Path
name,pipeline=sys.argv[1:3]
r=Path('/workspaces/kprog-raw/aframe138');s=Path('/var/tmp/kprog-tmp/aframe138')
resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
command=['/usr/bin/opt-18','-debug-pass-manager','-time-passes','-passes='+pipeline,str(s/'input.bc'),'-o',str(s/(name+'.bc'))]
start=time.time()
with (r/(name+'.log')).open('w') as log: p=subprocess.run(command,stdout=log,stderr=log,stdin=subprocess.DEVNULL)
d=dict(command=command,returncode=p.returncode,seconds=round(time.time()-start,2),max_rss_kb=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
(r/(name+'.json')).write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d))
