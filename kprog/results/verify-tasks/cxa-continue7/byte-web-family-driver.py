import csv,hashlib,json,os,subprocess,sys,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-spill5');state=raw/'byte-web-family-state.json'
w=Path('/var/tmp/kprog-worktrees/kprog-cxa-spill5')
vindex='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
sys.path.insert(0,str(Path(vindex).parent));from vindex import request_context

def record(**values):state.write_text(json.dumps(dict(workers=1,**values),indent=2))
def active(pid,token):
    try:return token.encode() in Path('/proc/'+str(pid)+'/cmdline').read_bytes()
    except FileNotFoundError:return False
record(status='queued',after_mir_pid=36211)
while active(36211,'byte-web-resume.py'):time.sleep(5)
f=raw/'byte-web-frame.json'
if not f.exists():record(status='frame-output-absent');raise SystemExit(0)
frame=json.loads(f.read_text())
if frame['exit']!=0 or not frame['stack_sizes']or max(frame['stack_sizes'])>512:
    record(status='frame-remaining',frame=frame);raise SystemExit(0)
with Path('/workspaces/kprog-raw/coordinator/vindex.tsv').open()as f:
    accepted={r['request']for r in csv.DictReader(f,delimiter='\t')if r['verdict']=='accepted'}
rows=[r.split('\t')for r in(raw/'family16.tsv').read_text().splitlines()]
rows=[r for r in rows if r[0]+'-'+r[2]not in accepted]
(raw/'family16.tsv').write_text(''.join('\t'.join(r)+'\n'for r in rows))
if not rows:record(status='retained-acceptances');raise SystemExit(0)
record(status='generating',frame=frame)
env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
with(raw/'byte-web-family-gen.log').open('w')as log:
    rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 python3 "$1"','generate',str(raw/'generate-byte-web-family.py')],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
record(status='generated',generation_exit=rc,frame=frame)
# The counted family owns the current serial load continuation.
while active(22813,'resume-family.py'):time.sleep(5)
# Resolve the current counted driver by its exact script argument as well.
while True:
    running=False
    for item in Path('/proc').iterdir():
        if not item.name.isdigit():continue
        try:args=(item/'cmdline').read_bytes().split(b'\0')
        except (FileNotFoundError,PermissionError,ProcessLookupError):continue
        if len(args)>1 and args[1]==b'/workspaces/kprog-raw/cxa-counted4/two-latch3-driver.py':running=True
    if not running:break
    time.sleep(5)
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');binary_hash=hashlib.sha256(binary.read_bytes()).hexdigest()
inner=raw/'inner-byte-web';selected=[];observations=[]
for row in rows:
    key=row[0]+'-'+row[2];directory=raw/'gen-byte-web'/key
    f=directory/'gen.json'
    if not f.exists()or json.loads(f.read_text()).get('status')!='generated':observations.append(dict(request=key,status='generation-error'));continue
    art=json.loads((directory/'artifacts.json').read_text())
    shape=json.loads((inner/(key+'.json')).read_text())
    context=request_context(row,art,binary_hash,shape);ctx=raw/(key+'.byte-web.context.json');ctx.write_text(json.dumps(context,indent=2))
    p=subprocess.run(['python3',vindex,'claim',str(directory/'trusted_arm64.bpf.o'),str(ctx),'cxa-spill5'],capture_output=True,text=True)
    (raw/(row[2]+'.byte-web-claim.txt')).write_text(p.stdout+p.stderr)
    observations.append(dict(request=key,claim_exit=p.returncode,claim=p.stdout.strip()))
    if p.returncode==1:selected.append(row)
(raw/'byte-web-claims.json').write_text(json.dumps(observations,indent=2))
if not selected:record(status='retained-or-deferred',observations=observations);raise SystemExit(0)
req=raw/'byte-web-load.tsv';req.write_text(''.join('\t'.join(r)+'\n'for r in selected));out=raw/'verdicts-byte-web'
env.update(REQ=str(req),INNER=str(inner),VERIFY_B=str(binary),CPUS='12-13',VCPUS='2',MEM='16G')
record(status='loading',requests=[r[0]+'-'+r[2]for r in selected])
with(raw/'byte-web-family-guest.log').open('w')as log:
    rc=subprocess.run(['bash',str(w/'kprog/verify/run_guest_arm64.sh'),'1',str(raw/'gen-byte-web'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
results=[]
for row in selected:
    key=row[0]+'-'+row[2];p=out/(key+'.json')
    if not p.exists():results.append(dict(request=key,status='no-verdict'));continue
    d=json.loads(p.read_text());results.append(d)
    if d.get('status')in('accepted','refused'):
        with(raw/(row[2]+'.byte-web-add.log')).open('w')as log:
            subprocess.run(['python3',vindex,'add',str(raw/'gen-byte-web'/key/'trusted_arm64.bpf.o'),str(raw/(key+'.byte-web.context.json')),d['status'],str(out/(key+'.log.gz')),'cxa-spill5'],stdout=log,stderr=subprocess.STDOUT,check=True)
record(status='completed',guest_exit=rc,results=results)
