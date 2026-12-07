from pathlib import Path
import hashlib,json,subprocess,sys,os,datetime
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
from vindex import request_context
R=Path('/workspaces/kprog-raw/formal263');W=Path('/var/tmp/kprog-worktrees/kprog-formal263');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
row=(R/'request.tsv').read_text().strip().split('\t');key=row[0]+'-'+row[2];obj=R/'gen'/key/'trusted_x86.bpf.o'
old=Path('/workspaces/kprog-raw/formal260/gen')/key/'trusted_x86.bpf.o'
art=json.loads(obj.with_name('artifacts.json').read_text())
inner=Path('/workspaces/kprog-raw/formal259/inner')
ctx=request_context(row,art,hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest(),json.loads((inner/(key+'.json')).read_text()))
cp=R/'context.json';cp.write_text(json.dumps(ctx,indent=2)+'\n')
records={}
for name,cmd in [('bsame',['python3',str(T/'bsame.py'),str(old),str(obj)]),('lookup',['python3',str(T/'vindex.py'),'lookup',str(obj),str(cp)])]:
 p=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,text=True);records[name]=dict(rc=p.returncode,stdout=p.stdout,stderr=p.stderr)
 (R/(name+'.json')).write_text(json.dumps(records[name],indent=2)+'\n')
 print(name,p.returncode,p.stdout[:240],flush=True)
if records['bsame']['stdout'].startswith('same '):
 (R/'validate.status').write_text('same; retained verdict\n');sys.exit(0)
if records['bsame']['rc'] not in [0,1]:raise RuntimeError(records['bsame'])
p=subprocess.run(['python3',str(T/'vindex.py'),'claim',str(obj),str(cp),'formal263'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
claim=dict(rc=p.returncode,stdout=p.stdout,stderr=p.stderr);(R/'claim.json').write_text(json.dumps(claim,indent=2)+'\n');print('claim',p.returncode,p.stdout[:240],flush=True)
if p.returncode!=1:
 (R/'validate.status').write_text({0:'retained',2:'error',3:'busy'}[p.returncode]+'\n');sys.exit(0)
identity=dict(generation_commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip(),verification_commit=subprocess.check_output(['git','-C',str(W),'log','-1','--format=%H','--','kprog/verify'],text=True).strip(),binary_sha256=ctx['verify_b_sha256'],started=datetime.datetime.now(datetime.timezone.utc).isoformat())
(R/'verification-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
env=dict(os.environ,REQ=str(R/'request.tsv'),INNER=str(inner),CPUS='16-19',VCPUS='4')
p=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'1',str(R/'gen'),str(R/'verdicts')],env=env,stdin=subprocess.DEVNULL)
(R/'guest-exit.json').write_text(json.dumps(dict(rc=p.returncode))+'\n')
rp=R/'verdicts'/(key+'.json');log=R/'verdicts'/(key+'.log.gz')
if not rp.exists():
 (R/'validate.status').write_text('load ended without verdict\n');sys.exit(1)
rec=json.loads(rp.read_text());assert rec['status'] in ['accepted','refused'],rec
p=subprocess.run(['python3',str(T/'vindex.py'),'add',str(obj),str(cp),rec['status'],str(log),'formal263'],stdin=subprocess.DEVNULL,text=True,capture_output=True)
(R/'vindex-add.json').write_text(json.dumps(dict(rc=p.returncode,stdout=p.stdout,stderr=p.stderr),indent=2)+'\n');assert p.returncode==0,p.stderr
(R/'validate.status').write_text(rec['status']+'\n');print('verdict',rec['status'],flush=True)
