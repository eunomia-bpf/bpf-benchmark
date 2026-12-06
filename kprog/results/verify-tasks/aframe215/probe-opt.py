from pathlib import Path
import subprocess,resource,time,json
raw=Path('/workspaces/kprog-raw/aframe215');start=time.monotonic()
command=['opt-18','-debug-pass-manager','-passes=function(simplifycfg,mem2reg),default<O2>','/var/tmp/kprog-tmp/aframe214/candidate.bc','-o','/var/tmp/kprog-tmp/aframe215/promoted.bc']
with (raw/'probe-opt.log').open('w') as log:
 r=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
(raw/'probe-opt.json').write_text(json.dumps(dict(command=command,returncode=r.returncode,seconds=time.monotonic()-start,peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))+'\n')
