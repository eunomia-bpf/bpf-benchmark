import json,os,resource,subprocess,time,hashlib
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe228');T=Path('/var/tmp/kprog-tmp/aframe228')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
(R/'compact-v2-start.json').write_text(json.dumps(dict(pid=os.getpid(),started=time.time()),indent=2)+'\n')
commands=[('repack-v2',[str(T/'optimizer-region'),str(T/'promoted.bc'),str(T/'repacked-v2.bc'),'--repack','0']),('promote-private-v2',['opt-18','-passes=function(sroa,simplifycfg),globaldce',str(T/'repacked-v2.bc'),'-o',str(T/'compact-v2.bc')]),('capture-uses-v2',[str(T/'capture-uses'),str(T/'compact-v2.bc')]),('capture-fields-v2',[str(T/'capture-fields'),str(T/'compact-v2.bc')]),('inventory-v2',['/var/tmp/kprog-tmp/aframe225/count-names',str(T/'compact-v2.bc')])]
results=[]
for name,cmd in commands:
 t=time.monotonic()
 with (R/(name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log);_,s,u=os.wait4(p.pid,0)
 row=dict(stage=name,returncode=os.waitstatus_to_exitcode(s),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd);results.append(row)
 (R/'compact-v2-stages.json').write_text(json.dumps(results,indent=2)+'\n')
 if row['returncode']:break
 if name=='reconstruct':
  q=T/'reconstructed.bc';(R/'reconstruction-identity.json').write_text(json.dumps(dict(path=str(q),sha256=hashlib.file_digest(q.open('rb'),'sha256').hexdigest(),bytes=q.stat().st_size,source='llvm-link of aframe224 extracted entry.bc and helper.bc; new deterministic input, not the absent original'),indent=2)+'\n')
