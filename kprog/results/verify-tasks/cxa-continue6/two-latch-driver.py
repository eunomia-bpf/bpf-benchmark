import hashlib,json,os,subprocess,sys,time
from pathlib import Path
raw=Path('/workspaces/kprog-raw/cxa-counted4')
prior=Path('/workspaces/kprog-raw/cxa-countloops')
work=Path('/var/tmp/kprog-worktrees/kprog-cxa-counted4')
state=raw/'two-latch-state.json'
vindex='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
sys.path.insert(0,str(Path(vindex).parent))
from vindex import request_context

def record(**data):
    state.write_text(json.dumps(dict(workers=1,source_commit='023a970255',**data),indent=2))
def active(pid,token):
    try:return token.encode() in Path('/proc/'+str(pid)+'/cmdline').read_bytes()
    except FileNotFoundError:return False
record(status='queued',after_mir_pid=29971)
while active(29971,'prebyte-trial.py'):time.sleep(5)
row=(prior/'filter.tsv').read_text().splitlines()[0].split('\t')
key=row[0]+'-'+row[2]
req=raw/'two-latch-requests.tsv';req.write_text('\t'.join(row)+'\n')
gen=raw/'gen-two-latch';out=raw/'verdicts-two-latch'
env=dict(os.environ,ARCH='arm64',KERNEL_BTF='/workspaces/.agent-state/kprog-ck/build-arm64/vmlinux')
record(status='generating')
with(raw/'two-latch-gen.log').open('w')as log:
    rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 python3 "$1" "$2" "$3" "$4" 1','generate',str(work/'kprog/verify/gen.py'),str(req),str(gen),'/var/tmp/kprog-tmp/cxa-counted4/two-latch'],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
info=gen/key/'gen.json'
if not info.exists()or json.loads(info.read_text()).get('status')!='generated':
    record(status='generation-error',exit=rc);raise SystemExit(0)
record(status='frame-iteration')
with(Path('/workspaces/kprog-raw/cxa-spill5/byte-load-trial.log')).open('w')as log:
    frame_rc=subprocess.run(['bash','-c','ulimit -v 6291456; exec taskset -c 14 python3 "$1" "$2"','frame','/workspaces/kprog-raw/cxa-spill5/byte-load-trial.py','/var/tmp/kprog-tmp/cxa-spill5/cache/arm64_qemu_corpus_19700101_000003_665543-post-7Jk1zZ/trusted_arm64.bpf.before.mir'],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
(raw/'serial-frame-exit.json').write_text(json.dumps(dict(exit=frame_rc,workers=1)))
obj=gen/key/'trusted_arm64.bpf.o'
old=prior/'gen6'/key/'trusted_arm64.bpf.o'
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py',str(old),str(obj)],capture_output=True,text=True)
(raw/'two-latch-bsame.txt').write_text(p.stdout+p.stderr)
if p.returncode!=0:record(status='comparison-error',exit=p.returncode);raise SystemExit(0)
if p.stdout.split()[0]=='same':record(status='retained-refusal',comparison=p.stdout.strip());raise SystemExit(0)
art=json.loads((gen/key/'artifacts.json').read_text())
previous=json.loads((prior/(key+'.gen6.context.json')).read_text())
binary=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
context=request_context(row,art,hashlib.sha256(binary.read_bytes()).hexdigest(),previous['inner_shapes'])
ctx=raw/(key+'.two-latch.context.json');ctx.write_text(json.dumps(context,indent=2))
while active(22813,'resume-family.py'):record(status='queued-load',after_family_pid=22813);time.sleep(5)
p=subprocess.run(['python3',vindex,'claim',str(obj),str(ctx),'cxa-counted4'],capture_output=True,text=True)
(raw/'two-latch-claim.txt').write_text(p.stdout+p.stderr)
if p.returncode!=1:
    record(status={0:'retained-verdict',3:'reserved-elsewhere'}.get(p.returncode,'claim-error'),claim_exit=p.returncode,claim=p.stdout.strip());raise SystemExit(0)
record(status='loading')
env.update(REQ=str(req),INNER=str(prior/'inner'),VERIFY_B=str(binary),CPUS='12-13',VCPUS='2',MEM='16G')
with(raw/'two-latch-guest.log').open('w')as log:
    rc=subprocess.run(['bash',str(work/'kprog/verify/run_guest_arm64.sh'),'1',str(gen),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT).returncode
verdict=out/(key+'.json')
if not verdict.exists():record(status='no-verdict',guest_exit=rc);raise SystemExit(0)
d=json.loads(verdict.read_text())
if d.get('status')in('accepted','refused'):
    with(raw/'two-latch-index-add.log').open('w')as log:
        subprocess.run(['python3',vindex,'add',str(obj),str(ctx),d['status'],str(out/(key+'.log.gz')),'cxa-counted4'],stdout=log,stderr=subprocess.STDOUT,check=True)
record(status='completed',guest_exit=rc,verdict=d)
