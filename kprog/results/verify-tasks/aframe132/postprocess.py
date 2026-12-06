from pathlib import Path
import subprocess,time,json,tarfile,datetime
R=Path('/workspaces/kprog-raw/aframe132')
archive=R/'aframe132-batch-132-result.tar.gz'
assert archive.exists()
out=R/'result';out.mkdir(exist_ok=True)
with tarfile.open(archive) as t:
 for m in t.getmembers():
  if m.isfile() and '/' not in m.name:
   (out/m.name).write_bytes(t.extractfile(m).read())
req='arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
result=json.loads((out/(req+'.json')).read_text())
assert result['status'] in ('accepted','refused'),result
log=next(p for p in (out/(req+'.log.gz'),out/(req+'.log')) if p.exists())
cmd=['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',str(R/'gen-specialized'/req/'trusted_arm64.bpf.o'),str(R/'context.json'),result['status'],str(log),'aframe132']
p=subprocess.run(cmd,text=True,capture_output=True)
(R/'index-add.json').write_text(p.stdout)
(R/'index-add.stderr').write_text(p.stderr)
p.check_returncode()
v=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(log)],capture_output=True,text=True,check=True)
(R/'verdict-summary.txt').write_text(v.stdout)
(R/'load-summary.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_commit':'5fb93da3b0d9a94bb6f8f9696026123796fd538a','result':result,'vlog':v.stdout},indent=2)+'\n')
(R/'index.done').write_text('indexed\n')
print('indexed verdict',result['status'],flush=True)

w='/var/tmp/kprog-worktrees/kprog-aframe132'
action='land' if result['status']=='accepted' else 'drop'
with (R/('worktree-'+action+'.log')).open('xb') as f:
 p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh',action,'aframe132'],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
(R/('worktree-'+action+'.rc')).write_text(str(p.returncode)+'\n')

import os,signal
pid=int((R/'load-server.pid').read_text())
p=Path('/proc')/str(pid)/'cmdline'
if p.exists() and str(R/'load-server.py').encode() in p.read_bytes():
 os.kill(pid,signal.SIGTERM)
 (R/'server-stopped').write_text('matched command line; stopped\n')

(R/'postprocess.done').write_text('indexed; worktree action recorded\n')
with (R/'finalize.log').open('w') as f:
 subprocess.run(['python3',str(R/'finalize.py')],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,check=True)
