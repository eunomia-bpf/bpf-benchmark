import json,os,resource,subprocess,time,hashlib
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe228');T=Path('/var/tmp/kprog-tmp/aframe228')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
(R/'full-driver-start.json').write_text(json.dumps(dict(pid=os.getpid(),started=time.time()),indent=2)+'\n')
commands=[('reconstruct',['llvm-link-18','/var/tmp/kprog-tmp/aframe224/entry.bc','/var/tmp/kprog-tmp/aframe224/helper.bc','-o',str(T/'reconstructed.bc')]),('promote-folded',['opt-18','-passes=function(sroa,simplifycfg),globaldce',str(T/'reconstructed.bc'),'-o',str(T/'promoted.bc')]),('repack',[str(T/'optimizer-region'),str(T/'promoted.bc'),str(T/'repacked.bc'),'--repack','0']),('promote-private',['opt-18','-passes=function(sroa,simplifycfg),globaldce',str(T/'repacked.bc'),'-o',str(T/'compact.bc')]),('capture-uses',[str(T/'capture-uses'),str(T/'compact.bc')]),('capture-fields',[str(T/'capture-fields'),str(T/'compact.bc')]),('inventory',['/var/tmp/kprog-tmp/aframe225/count-names',str(T/'compact.bc')])]
results=[]
for name,cmd in commands:
 t=time.monotonic()
 with (R/(name+'.log')).open('w') as log:
  p=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=log,stderr=log);_,s,u=os.wait4(p.pid,0)
 row=dict(stage=name,returncode=os.waitstatus_to_exitcode(s),seconds=time.monotonic()-t,peak_rss_kib=u.ru_maxrss,command=cmd);results.append(row)
 (R/'full-stages.json').write_text(json.dumps(results,indent=2)+'\n')
 if row['returncode']:break
 if name=='reconstruct':
  q=T/'reconstructed.bc';(R/'reconstruction-identity.json').write_text(json.dumps(dict(path=str(q),sha256=hashlib.file_digest(q.open('rb'),'sha256').hexdigest(),bytes=q.stat().st_size,source='llvm-link of aframe224 extracted entry.bc and helper.bc; new deterministic input, not the absent original'),indent=2)+'\n')
