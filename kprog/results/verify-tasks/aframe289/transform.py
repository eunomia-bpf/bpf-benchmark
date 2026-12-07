import subprocess,resource,time,json
from pathlib import Path
raw=Path('/workspaces/kprog-raw/aframe289');scratch=Path('/var/tmp/kprog-tmp/aframe289')
commands=[['/var/tmp/kprog-tmp/aframe289/optimizer-region','/var/tmp/kprog-tmp/aframe281/codegen-capture/codegen-input.bc',str(scratch/'resolved.bc'),'--resolve-offsets','0'],['opt-18','-passes=function(sroa,simplifycfg),globaldce,verify',str(scratch/'resolved.bc'),'-o',str(scratch/'scalar.bc')]]
records=[]
for i,cmd in enumerate(commands):
 start=time.monotonic()
 with (raw/f'transform-{i}.log').open('w') as log:r=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 records.append(dict(command=cmd,returncode=r.returncode,seconds=time.monotonic()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))
 (raw/'transform-resource.json').write_text(json.dumps(records,indent=2)+'\n')
 if r.returncode:break
(raw/'transform-finished.json').write_text(json.dumps(records[-1]))
