"""Generate two process-event representatives, then record their first observations."""
import datetime,json,os,subprocess
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-event35');work=Path('/var/tmp/kprog-worktrees/kprog-cxa-event35')
def record(**v):(raw/'driver-state.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=1,**v),indent=2)+'\n')
record(status='generating',candidate=json.loads((raw/'initial.json').read_text())['candidate'])
env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with(raw/'generation.log').open('w')as out:
 rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 12-13 python3 -I "$1"','generation',str(raw/'generate.py')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
record(status='generation complete',generation_exit=rc)
with(raw/'verification-driver.log').open('w')as out:
 check=subprocess.run(['python3','-I',str(raw/'verify.py')],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT).returncode
record(status='observations complete',generation_exit=rc,verification_exit=check)
