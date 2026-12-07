import gzip,json,resource,shutil,subprocess,time,hashlib
from pathlib import Path
raw=Path('/workspaces/kprog-raw/aframe289');scratch=Path('/var/tmp/kprog-tmp/aframe289');work=Path('/var/tmp/kprog-worktrees/kprog-aframe289')
source=scratch/'scalar.bc';typed=scratch/'final.bc';obj=scratch/'post-5VMIVk.bpf.o'
records=[]
commands=[['/var/tmp/kprog-tmp/aframe289/optimizer-region',str(source),str(typed),'--compact-align','0'],['llc-18','-O2','-march=bpf','-mcpu=v4','-regalloc=basic','-bpf-stack-size=4096','-print-before=prologepilog','-filter-print-funcs=trusted_arm64_arm64_sim_xdp','-filetype=obj',str(typed),'-o',str(obj)]]
identity=dict(source_commit=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip(),request='post-5VMIVk',retained_input='/var/tmp/kprog-tmp/aframe281/codegen-capture/codegen-input.bc',input_sha256='c23d86398502714cc9630b12b3b3a7d621f38d761b23c36f3b94b80a0c8b178e')
(raw/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
for index,command in enumerate(commands):
 start=time.monotonic()
 with gzip.open(raw/f'codegen-{index}.log.gz','wb',compresslevel=1) as log:
  p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  (raw/'codegen-child.json').write_text(json.dumps(dict(pid=p.pid,command=command))+'\n')
  shutil.copyfileobj(p.stderr,log,length=1024*1024);rc=p.wait()
 records.append(dict(command=command,returncode=rc,seconds=time.monotonic()-start,maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))
 (raw/'codegen-resource.json').write_text(json.dumps(records,indent=2)+'\n')
 if rc:break
(raw/'codegen-finished.json').write_text(json.dumps(dict(records=records,object_exists=obj.exists(),object_bytes=obj.stat().st_size if obj.exists() else 0),indent=2)+'\n')
