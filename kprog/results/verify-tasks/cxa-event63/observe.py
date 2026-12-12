"""Complete the pending first observation with retained request map shapes."""
import csv,datetime,hashlib,json,os,subprocess,sys
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-event63');prior=Path('/workspaces/kprog-raw/cxa-event35')
index='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
sys.path.insert(0,str(Path(index).parent))
from vindex import request_context
key='arm64_qemu_corpus_19700101_000003_665543-post-7d0EC6'
def record(**values):
 (raw/'state.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),workers=1,kernel_release=Path('/workspaces/.agent-state/kprog-ck/build-arm64/include/config/kernel.release').read_text().strip(),requested_kernel_check='Linux 6.19.6 unperformed',**values),indent=2)+'\n')
rows=list(csv.reader((prior/'requests.tsv').open(),delimiter='\t'));row=next(r for r in rows if r[0]+'-'+r[2]==key)
records=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
retained=[r for r in records if r['request']==key]
if any(r['verdict']=='accepted'for r in retained):
 record(status='retained acceptance',request=key);raise SystemExit(0)
if not retained:
 record(status='recorded request context absent',request=key);raise SystemExit(1)
previous=json.loads(retained[-1]['context']);inner=raw/'inner';inner.mkdir(exist_ok=True)
(inner/(key+'.json')).write_text(json.dumps(previous['inner_shapes'])+'\n')
(raw/'context-origin.json').write_text(json.dumps(dict(request=key,prior_index_key=retained[-1]['key'],prior_context=previous),indent=2)+'\n')
g=prior/'gen'/key;art=json.loads((g/'artifacts.json').read_text());source=json.loads((g/'gen.json').read_text())
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
context=request_context(row,art,hashlib.sha256(binary.read_bytes()).hexdigest(),previous['inner_shapes'],previous['globals']);ctx=raw/'context.json';ctx.write_text(json.dumps(context,indent=2)+'\n')
obj=g/'trusted_arm64.bpf.o'
claim=subprocess.run(['python3',index,'claim',str(obj),str(ctx),'cxa-event63'],capture_output=True,text=True)
(raw/'claim.log').write_text(claim.stdout+claim.stderr)
if claim.returncode==0:
 record(status='retained verdict',request=key,observation=json.loads(claim.stdout),source_commit=source['source_commit']);raise SystemExit(0)
if claim.returncode!=1:
 record(status='claim deferred'if claim.returncode==3 else'claim error',request=key,exit=claim.returncode,detail=claim.stdout+claim.stderr);raise SystemExit(0)
req=raw/'requests.tsv';req.write_text('\t'.join(row)+'\n');out=raw/'verdicts'
record(status='loading',request=key,source_commit=source['source_commit'],combined_frame_bytes=448,prior_shape_index_key=retained[-1]['key'])
env=dict(os.environ,REQ=str(req),INNER=str(inner),CPUS='8-11',VCPUS='2',MEM='16G')
with(raw/'guest.log').open('w')as log:
 result=subprocess.run(['/workspaces/repository/kprog/verify/run_guest_arm64.sh','1',str(prior/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
result_file=out/(key+'.json');load_log=out/(key+'.log.gz')
if not result_file.exists():
 record(status='guest observation absent',request=key,exit=result.returncode);raise SystemExit(1)
observation=json.loads(result_file.read_text())
if observation['status']in('accepted','refused','load-error')and load_log.exists():
 with(raw/'index-add.log').open('w')as log:
  add=subprocess.run(['python3',index,'add',str(obj),str(ctx),observation['status'],str(load_log),'cxa-event63'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
  if add.returncode:
   record(status='observation retained; index update incomplete',observation=observation,exit=add.returncode);raise SystemExit(add.returncode)
record(status='observed',request=key,source_commit=source['source_commit'],observation=observation,log=str(load_log))
