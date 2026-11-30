from pathlib import Path
from datetime import datetime,timezone
import fcntl,hashlib,json,os,subprocess,sys,traceback
out=Path(sys.argv[1]);logs=Path('/workspaces/kprog-raw/one-image-runs');checklog=logs/'check.log'
r=dict(pid=os.getpid(),started=datetime.now(timezone.utc).isoformat(),status=None,command=['make','-f','kprog/perf/one-image/Makefile','check','CPUS=16-19'],logs=str(logs),check_log_before_bytes=checklog.stat().st_size if checklog.exists() else 0,existing_log_names=sorted(p.name for p in logs.glob('*check-*.log')))
def save(): (out/'controller.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
 with open('/workspaces/.agent-state/kprog-lanes/locks/image','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_SH)
  current=json.loads(subprocess.check_output(['docker','image','inspect','bpf-benchmark/kprog:current']))[0]
  assert current['Id']=='sha256:9c3a8c7fbf6e2d3a4a9bd5ec07b86f4ae3412b5b61b72501d4e47cf045160021'
  r['image_id']=current['Id'];r['source_commit']='a7cecb664b39251335f3119d63e4a4de4d992a53';export=Path('.cache/container-images/x86_64-runner-runtime.image.tar');assert export.is_file() and not export.is_symlink();r['export_sha256']=hashlib.sha256(export.read_bytes()).hexdigest();assert r['export_sha256']=='89fdb2a7eb9639d00bb89aa1c8339832c9252d7f895b325027b8bab6763c4405';save()
  with (out/'check-entry.log').open('w') as log:
   r['status']=subprocess.run(r['command'],stdout=log,stderr=subprocess.STDOUT).returncode
  base=json.loads(Path('/workspaces/kprog-raw/perf/remove-verification-layer-20261130/frozen-before.json').read_text())
  assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in base.items())
  r['frozen_files_unchanged_after']=len(base)
except Exception as error:
 r.update(status=1,error=repr(error),traceback=traceback.format_exc())
r['finished']=datetime.now(timezone.utc).isoformat();save();(out/'exit-code').write_text(str(r['status'])+'\n')
raise SystemExit(r['status'])
