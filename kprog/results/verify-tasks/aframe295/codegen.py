import os,resource,time,json,importlib.util,subprocess,hashlib
from pathlib import Path
R=Path('/workspaces/kprog-raw/aframe295'); W=Path('/var/tmp/kprog-worktrees/kprog-aframe295')
resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
spec=importlib.util.spec_from_file_location('candidate',W/'kprog/arm64/trusted_specializer.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
os.environ['KPROG_ARM64_CODEGEN_CAPTURE']=str(R/'codegen')
source=Path('/var/tmp/kprog-tmp/aframe291/final.bc');obj=Path('/var/tmp/kprog-tmp/aframe295/post-5VMIVk.bpf.o')
start=time.monotonic();rc=0;error=None
try:m.emit_region_codegen(source,obj,lambda c:subprocess.run(list(map(str,c)),check=True,stdin=subprocess.DEVNULL))
except Exception as e:rc=1;error=str(e)
record=dict(returncode=rc,error=error,seconds=time.monotonic()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,object=str(obj),object_bytes=obj.stat().st_size if obj.exists() else 0,typed_input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),source_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],stdin=subprocess.DEVNULL,text=True).strip(),input_provenance='aframe291 final.bc; no fresh frontend generation')
(R/'codegen-finished.json').write_text(json.dumps(record,indent=2)+'\n')
