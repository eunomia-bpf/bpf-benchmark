from pathlib import Path
import datetime,hashlib,json,os,shutil,subprocess,sys
R=Path('/workspaces/kprog-raw/xframe103')
W=Path('/var/tmp/kprog-worktrees/kprog-xframe101')
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T))
from vindex import request_context
report={'task':'xframe103','request':'post-0s9h2j','checker_loads':0,'generating_commit':'c37449a5f1056cd381c722aa2e6f6315392bca56','frames':[504],'rounded_chain':512,'started':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 (R/'load.json').write_text(json.dumps(report,indent=2)+'\n')
def call(args,log,env=None):
 with (R/log).open('w') as stream:
  return subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,env=env).returncode
try:
 req=R/'requests.tsv';shutil.copyfile('/workspaces/kprog-raw/xframe101/requests.tsv',req)
 row=req.read_text().strip('\n').split('\t');key=row[0]+'-'+row[2]
 g=Path('/workspaces/kprog-raw/xframe101/gen')/key;new=g/'trusted_x86.bpf.o'
 comparison=json.loads(Path('/workspaces/kprog-raw/xframe101/finish-xframe102.json').read_text())
 assert comparison['comparison'].startswith('different:') and comparison['comparison_exit']==0
 report['comparison']=comparison['comparison'];report['old_object']=comparison['old_object']
 out=R/'verdicts';out.mkdir(exist_ok=False);inner=out/'inner';inner.mkdir()
 shapes=Path('/workspaces/repository/kprog/results/verify-baseline-20261202/inner-shapes')/(key+'.json')
 shutil.copyfile(shapes,inner/shapes.name);report['inner_shapes_source']=str(shapes)
 binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
 context=request_context(row,json.loads((g/'artifacts.json').read_text()),hashlib.sha256(binary.read_bytes()).hexdigest(),json.loads(shapes.read_text()))
 cp=R/'context.json';cp.write_text(json.dumps(context,indent=2)+'\n')
 report['verify_source_commit']=subprocess.check_output(['git','-C','/workspaces/repository','log','-1','--format=%H','--','kprog/verify/verify_guest.py'],text=True,stdin=subprocess.DEVNULL).strip()
 report['verify_guest_sha256']=hashlib.sha256(Path('/workspaces/repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest()
 rc=call(['python3',T/'vindex.py','claim',new,cp,'xframe103'],'claim.log');report['claim_exit']=rc
 if rc in (0,3):
  report['status']='retained' if rc==0 else 'busy';save();sys.exit(0)
 if rc!=1:raise RuntimeError('claim input/index error')
 report['status']='reserved';save()
 env=dict(os.environ,REQ=str(req),INNER=str(inner),CPUS='8-11')
 rc=call(['bash',W/'kprog/verify/run_guest.sh','1',g.parent,out],'guest.log',env)
 report['guest_exit']=rc
 rec=json.loads((out/(key+'.json')).read_text());report['load_result']=rec
 if rec['status'] not in ('accepted','refused'):raise RuntimeError('guest ended without a checker verdict; preserve claim')
 report['checker_loads']=1
 rc=call(['python3',T/'vindex.py','add',new,cp,rec['status'],out/(key+'.log.gz'),'xframe103'],'add.log');report['add_exit']=rc
 if rc:raise RuntimeError('index add failed; preserve claim')
 report['status']=rec['status'];save()
except Exception as exc:
 report['status']='error';report['error']=str(exc);save();raise
finally:
 report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
 print(json.dumps({k:v for k,v in report.items() if k in ('status','checker_loads','claim_exit','error')}),flush=True)
