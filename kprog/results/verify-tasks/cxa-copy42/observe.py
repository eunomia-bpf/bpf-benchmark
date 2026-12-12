"""Resume a copy observation after guest memory exhaustion."""
import datetime,json,os,subprocess
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-copy42');prior=Path('/workspaces/kprog-raw/cxa-amaploops/trip-bound')
key='arm64_qemu_corpus_19700101_000003_665543-post-Z9ztjU';obj=prior/'gen'/key/'trusted_arm64.bpf.o';context=prior/(key+'.context.json')
index='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
def record(**values):(raw/'observation.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=1,kernel_release='7.0.0-rc2+',**values),indent=2)+'\n')
claim=subprocess.run(['python3',index,'claim',str(obj),str(context),'cxa-copy42'],capture_output=True,text=True)
(raw/'claim.log').write_text(claim.stdout+claim.stderr)
if claim.returncode==0:record(status='retained',observation=json.loads(claim.stdout));raise SystemExit(0)
if claim.returncode!=1:record(status='claim deferred'if claim.returncode==3 else'claim error',exit=claim.returncode);raise SystemExit(0)
record(status='loading',source_commit='fff2d0a9a4f57fe2ae9dc0e775a6fca0e205756f',memory='16G',prior_load_error=str(prior/'result.json'))
env=dict(os.environ,REQ=str(prior/'requests.tsv'),INNER='/workspaces/kprog-raw/cxa-amaploops/inner',CPUS='8-11',VCPUS='2',MEM='16G')
with(raw/'guest.log').open('w')as out:
 run=subprocess.run(['/workspaces/repository/kprog/verify/run_guest_arm64.sh','1',str(prior/'gen'),str(raw/'verdicts')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
p=raw/'verdicts'/(key+'.json');log=raw/'verdicts'/(key+'.log.gz')
if not p.exists():record(status='guest result absent',exit=run.returncode);raise SystemExit(1)
result=json.loads(p.read_text())
if result['status']in('accepted','refused','load-error')and log.exists():
 with(raw/'index-add.log').open('w')as out:subprocess.run(['python3',index,'add',str(obj),str(context),result['status'],str(log),'cxa-copy42'],stdout=out,stderr=subprocess.STDOUT,check=True)
record(status='observed',observation=result,log=str(log))
