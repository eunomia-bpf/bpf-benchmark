"""Generate two argument representatives, then record their first observations."""
import datetime,json,os,signal,subprocess
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-arg37');work=Path('/var/tmp/kprog-worktrees/kprog-cxa-arg37')
def record(**v):(raw/'driver-state.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=1,**v),indent=2)+'\n')
paused=False
p=Path('/proc/161678')
if p.exists()and b'cxa-event35/driver.py'in(p/'cmdline').read_bytes():
 if not any(line.startswith('State:')and'T (stopped)'in line for line in(p/'status').read_text().splitlines()):
  os.killpg(161678,signal.SIGSTOP);paused=True
  (raw/'generation-slot.json').write_text(json.dumps(dict(paused_pid=161678,reason='16-twin argument interval generation',workers=1))+'\n')
record(status='generating',candidate=json.loads((raw/'candidate.json').read_text())['candidate'])
try:
 env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
 with(raw/'generation.log').open('w')as out:
  rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-13 python3 -I "$1"','generation',str(raw/'generate.py')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
finally:
 p=Path('/proc/161678/cmdline')
 if paused and p.exists()and b'cxa-event35/driver.py'in p.read_bytes():
  os.killpg(161678,signal.SIGCONT)
  (raw/'resumed-process-event.json').write_text(json.dumps(dict(pid=161678,time=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
record(status='generation complete',generation_exit=rc)
with(raw/'verification-driver.log').open('w')as out:
 check=subprocess.run(['python3','-I',str(raw/'verify.py')],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
record(status='observations complete',generation_exit=rc,verification_exit=check)
