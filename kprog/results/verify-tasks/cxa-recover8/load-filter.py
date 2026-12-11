import hashlib,json,os,subprocess
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-recover8');prior=Path('/workspaces/kprog-raw/cxa-counted4');inputs=Path('/workspaces/kprog-raw/cxa-countloops')
key='arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2';gen=prior/'gen-two-latch3';out=raw/'verdicts-filter'
context=prior/(key+'.two-latch3.context.json');binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
if hashlib.sha256(binary.read_bytes()).hexdigest()!=json.loads(context.read_text())['verify_b_sha256']:raise SystemExit('recorded verification binary changed')
state=raw/'filter-state.json';state.write_text(json.dumps(dict(status='loading',source_commit='f79ed8cff9',workers=1)))
env=dict(os.environ,REQ=str(raw/'filter.tsv'),INNER=str(inputs/'inner'),VERIFY_B=str(binary),CPUS='12-13',VCPUS='2',MEM='16G')
with(raw/'filter-guest.log').open('x')as log:
    rc=subprocess.run(['bash','/workspaces/repository/kprog/verify/run_guest_arm64.sh','1',str(gen),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
p=out/(key+'.json')
if not p.exists():state.write_text(json.dumps(dict(status='no-verdict',guest_exit=rc,workers=1)));raise SystemExit(0)
d=json.loads(p.read_text())
if d.get('status')in('accepted','refused'):
    with(raw/'filter-index-add.log').open('x')as log:
        subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',str(gen/key/'trusted_arm64.bpf.o'),str(context),d['status'],str(out/(key+'.log.gz')),'cxa-recover8'],stdout=log,stderr=subprocess.STDOUT,check=True)
state.write_text(json.dumps(dict(status='completed',guest_exit=rc,verdict=d,source_commit='f79ed8cff9',workers=1),indent=2))
