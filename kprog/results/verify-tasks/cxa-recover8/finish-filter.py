import csv,hashlib,json,subprocess,sys,time,shutil
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-recover8');repo=Path('/workspaces/repository')
prior=Path('/workspaces/kprog-raw/cxa-counted4');inputs=Path('/workspaces/kprog-raw/cxa-countloops')
key='arm64_qemu_corpus_19700101_000003_665543-post-5sOQk2';obj=prior/'gen-two-latch3'/key/'trusted_arm64.bpf.o';ctx=prior/(key+'.two-latch3.context.json')
vindex='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py';sys.path.insert(0,str(Path(vindex).parent));from vindex import request_context,load_inputs
work=Path('/var/tmp/kprog-worktrees/kprog-cxa-filter8');state=raw/'filter-landing.json'
def record(**values):state.write_text(json.dumps(values,indent=2))
while True:
    p=subprocess.run(['python3',vindex,'lookup',str(obj),str(ctx)],capture_output=True,text=True)
    if p.returncode==0:
        retained=json.loads(p.stdout);break
    if p.returncode!=1:record(status='lookup-error',exit=p.returncode,output=p.stdout+p.stderr);raise SystemExit(p.returncode)
    try:active=b'cxa-recover8/load-filter.py'in Path('/proc/20443/cmdline').read_bytes()
    except FileNotFoundError:active=False
    if not active:record(status='load-interrupted',source_commit='f79ed8cff9');raise SystemExit(0)
    time.sleep(10)
if retained['verdict']!='accepted':record(status='observed',retained=retained);raise SystemExit(0)
if not work.exists():record(status='accepted-source-saved',retained=retained);raise SystemExit(0)
head=subprocess.check_output(['git','-C',str(work),'rev-parse','HEAD'],text=True).strip()
if not head.startswith('1af9f39f0d'):record(status='accepted-candidate-changed',candidate=head,retained=retained);raise SystemExit(0)
record(status='landing',candidate=head,retained=retained)
with(raw/'filter-land.log').open('x')as log:
    rc=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/wt.sh','land','cxa-filter8'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
if rc:record(status='landing-incomplete',exit=rc,retained=retained);raise SystemExit(rc)
landed=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
context=json.loads(ctx.read_text());artifact=json.loads((obj.parent/'artifacts.json').read_text());rows=[r.split('\t')for r in(inputs/'requests.tsv').read_text().splitlines()]
representative=next(r for r in rows if r[2]=='post-5sOQk2');native=Path(representative[4]).read_bytes();records=[]
for twin in json.loads((inputs/'twins.json').read_text())['post-5sOQk2']:
    request=twin[0]+'-'+twin[2];other=request_context(twin,artifact,context['verify_b_sha256'],context['inner_shapes'])
    if Path(twin[4]).read_bytes()!=native or twin[3]!=representative[3]or load_inputs(other)!=load_inputs(context):records.append(dict(request=request,status='different inputs'));continue
    path=raw/(request+'.filter-twin.context.json');path.write_text(json.dumps(other,indent=2))
    p=subprocess.run(['python3',vindex,'add',str(obj),str(path),'accepted',retained['log'],'cxa-recover8'],capture_output=True,text=True)
    records.append(dict(request=request,status='accepted'if p.returncode==0 else'index error',index_exit=p.returncode,index_output=p.stdout+p.stderr))
    if p.returncode:record(status='harvest-incomplete',landed=landed,records=records);raise SystemExit(p.returncode)
with Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as stream:accepted={r['request']for r in csv.DictReader(stream,delimiter='\t')if r['verdict']=='accepted'}
all_rows=[r.split('\t')for r in Path('/workspaces/kprog-raw/verify-arm64-20261202/requests.tsv').read_text().splitlines()]
count=sum(r[0]+'-'+r[2]in accepted for r in all_rows)
result=dict(status='landed',source_commit='f79ed8cff9',candidate=head,landed=landed,retained=retained,twins=records,accepted=count,total=len(all_rows),verifiable=sum(bool(r[3])or r[0]+'-'+r[2]in accepted for r in all_rows),kernel_release='7.0.0-rc2+',requested_kernel_check='Linux 6.19.6 unperformed')
record(**result)
receipt=repo/'kprog/results/verify-tasks/cxa-filter8-land';receipt.mkdir(parents=True,exist_ok=True)
(receipt/'result.json').write_text(json.dumps(result,indent=2));shutil.copyfile(retained['log'],receipt/'checker.log.gz');shutil.copyfile(obj.parent/'gen.json',receipt/'generation.json')
message=raw/'land-receipt-message.txt';message.write_text('Record AArch64 counted-loop acceptance and exact twin associations\n\nRetain the accepted B, landed source, first observation and exact native-input/context associations.\n')
with(raw/'filter-land-receipt.log').open('x')as log:
    subprocess.run(['/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','cxa-filter8-land',str(message),str(receipt/'result.json'),str(receipt/'checker.log.gz'),str(receipt/'generation.json')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,check=True)
