"""Land observed argument-family gains and retain completed scratch evidence."""
import datetime,json,os,shutil,subprocess,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-arg34');work=Path('/var/tmp/kprog-worktrees/kprog-cxa-arg34');scratch=Path('/var/tmp/kprog-tmp/cxa-arg34')
def record(**values):
 (raw/'finish-state.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),**values),indent=2)+'\n')
record(status='observations pending',after_pid=151842)
while not(raw/'loads-complete.json').exists():
 p=Path('/proc/151842/cmdline')
 if not p.exists()or b'cxa-arg34/verify-serial.py'not in p.read_bytes():
  record(status='continuation ended before final observation');raise SystemExit(0)
 time.sleep(10)
state=json.loads((raw/'verification.json').read_text())
observations=state.get('observations',[])
gains=[o for o in observations if o.get('status',o.get('verdict'))=='accepted'and o.get('request',o.get('key','')).endswith(('post-7Jk1zZ','post-JJoagQ'))]
removed=[];preserved=[]
if scratch.exists():
 for path in scratch.rglob('*'):
  if not path.is_file()or path.is_symlink():continue
  relative=path.relative_to(scratch);size=path.stat().st_size
  if path.suffix in {'.mir','.bc','.ll','.i','.o','.c','.h','.s','.tmp'}:
   removed.append(dict(path=str(path),bytes=size));path.unlink()
  else:
   target=raw/'scratch-evidence'/relative;target.parent.mkdir(parents=True,exist_ok=True)
   shutil.move(str(path),str(target));preserved.append(dict(source=str(path),destination=str(target),bytes=size))
 shutil.rmtree(scratch)
cleanup=dict(removed=removed,preserved=preserved,removed_bytes=sum(x['bytes']for x in removed))
(raw/'completed-scratch-cleanup.json').write_text(json.dumps(cleanup,indent=2)+'\n')
if not gains:record(status='observed refusals retained',observations=observations,cleanup=cleanup['removed_bytes']);raise SystemExit(0)
if not work.exists():record(status='accepted source saved; landing continuation required',observations=observations);raise SystemExit(0)
with(work/'kprog/docs/cleanup-log.md').open('a')as f:
 f.write('\n2026-12-12 cxa-arg34: removed completed compiler intermediates under /var/tmp/kprog-tmp/cxa-arg34; unclassified evidence moved to /workspaces/kprog-raw/cxa-arg34/scratch-evidence. Exact paths and sizes are retained in completed-scratch-cleanup.json.\n')
commands=[['git','-C',str(work),'add','kprog/docs/cleanup-log.md'],['git','-C',str(work),'commit','-m','Record completed ARM64 argument-frame compiler scratch cleanup'],['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land','cxa-arg34']]
with(raw/'finish-land.log').open('w')as out:
 for command in commands:
  rc=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
  if rc:record(status='accepted; landing continuation required',exit=rc,observations=observations);raise SystemExit(0)
with(raw/'finish-harvest.log').open('w')as out:
 rc=subprocess.run(['python3','-I',str(raw/'harvest.py'),str(raw),'cxa-arg34'],stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL).returncode
record(status='landed and harvested'if rc==0 else'landed; harvesting continuation required',observations=observations,cleanup=cleanup['removed_bytes'])
