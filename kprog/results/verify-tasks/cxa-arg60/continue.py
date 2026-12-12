"""Generate and observe the changed byte-control layout with one worker."""
import datetime,gzip,json,os,shutil,subprocess,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-arg57');work=Path('/var/tmp/kprog-worktrees/kprog-cxa-arg57');scratch=Path('/var/tmp/kprog-tmp/cxa-arg57')
def record(**v):(raw/'continuation.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=1,**v),indent=2)+'\n')
def active():
 try:return b'cxa-arg57/mir-trial-selectors.py'in Path('/proc/242368/cmdline').read_bytes()
 except FileNotFoundError:return False
record(status='measuring preserved-selector frame',measurement_pid=242368)
while active():
 if not work.exists():record(status='source saved during measurement');raise SystemExit(0)
 time.sleep(10)
report=raw/'mir-trial-selectors.json'
if not report.exists():record(status='measurement ended without a frame report');raise SystemExit(1)
frame=json.loads(report.read_text());record(status='frame measured',frames=frame['sizes'])
if max(frame['rounded'])>512:
 record(status='frame above 512 bytes; compaction continuation required',frames=frame['sizes']);raise SystemExit(0)
env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
record(status='generating preserved-selector argument representative',frames=frame['sizes'])
with(raw/'generation.log').open('w')as out:
 rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-13 python3 -I "$1"','generate',str(raw/'generate.py')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
record(status='generation completed',generation_exit=rc)
with(raw/'verification-driver.log').open('w')as out:
 rc=subprocess.run(['python3','-I',str(raw/'verify.py')],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
if rc:record(status='verification continuation required',verification_exit=rc);raise SystemExit(rc)
state=json.loads((raw/'verification.json').read_text());observations=state.get('observations',[])
record(status='observed',frames=state.get('frames'),observations=observations)
if not any(o.get('status',o.get('verdict'))=='accepted'for o in observations):raise SystemExit(0)
# Keep the measured inputs before removing completed compiler products.
ordered=scratch/'mir/argument.bpf.ordered.mir'
if ordered.exists():
 with ordered.open('rb')as src,gzip.open(raw/'diagnostic.ordered.mir.gz','wb',compresslevel=3)as dst:shutil.copyfileobj(src,dst)
removed=[];preserved=[]
for p in scratch.rglob('*'):
 if not p.is_file()or p.is_symlink():continue
 if p.suffix in {'.mir','.bc','.ll','.i','.o','.c','.h','.s','.tmp'}:
  removed.append(dict(path=str(p),bytes=p.stat().st_size));p.unlink()
 else:
  target=raw/'scratch-evidence'/p.relative_to(scratch);target.parent.mkdir(parents=True,exist_ok=True);preserved.append(dict(source=str(p),destination=str(target)));shutil.move(str(p),str(target))
shutil.rmtree(scratch)
(raw/'completed-scratch-cleanup.json').write_text(json.dumps(dict(removed=removed,preserved=preserved),indent=2)+'\n')
with(work/'kprog/docs/cleanup-log.md').open('a')as f:f.write('\n2026-12-12 cxa-arg57: removed completed compiler products under /var/tmp/kprog-tmp/cxa-arg57. Exact paths and sizes are retained in /workspaces/kprog-raw/cxa-arg57/completed-scratch-cleanup.json; other evidence moved into the same raw directory.\n')
with(raw/'land.log').open('w')as out:
 commands=[['git','-C',str(work),'diff','--stat'],['git','-C',str(work),'add','kprog/docs/cleanup-log.md'],['git','-C',str(work),'diff','--cached','--stat'],['git','-C',str(work),'commit','-m','Record completed ARM64 byte-control compiler scratch cleanup'],['git','-C',str(work),'merge','--no-edit','master','-m','Integrate current master before landing the ARM64 byte-control layout under kprog/docs/design.md'],['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land','cxa-arg57']]
 for command in commands:
  rc=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
  if rc:record(status='accepted; landing continuation required',exit=rc,observations=observations);raise SystemExit(rc)
with(raw/'harvest.log').open('w')as out:rc=subprocess.run(['python3','-I',str(raw/'harvest.py'),str(raw),'cxa-arg57'],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
record(status='landed and harvested'if rc==0 else'landed; twin association continuation required',observations=observations)
