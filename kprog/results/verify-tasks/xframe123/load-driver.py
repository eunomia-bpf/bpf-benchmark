from pathlib import Path
import datetime,hashlib,json,os,shutil,subprocess,sys
R=Path('/workspaces/kprog-raw/xframe123')
P=Path('/workspaces/kprog-raw/xframe122')
W=Path('/var/tmp/kprog-worktrees/kprog-xframe123')
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
key='x86_kvm_corpus_20261201_164031_677736-post-0s9h2j'
obj=P/'gen'/key/'trusted_x86.bpf.o'
report={'task':'xframe123','generating_commit':'305c5127162647f02b28ed9d97dc71a06b14fb32','recovered_commit':subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True,stdin=subprocess.DEVNULL).strip(),'prior_load_status':-9,'claim_owner':'xframe122','claim_repeated':False,'checker_loads':0,'started':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save(): (R/'load.json').write_text(json.dumps(report,indent=2)+'\n')
def call(args,log,env=None):
 with (R/log).open('w') as f:return subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=env).returncode
try:
 rc=call(['python3',T/'vindex.py','lookup',obj,P/'context.json'],'lookup.log')
 report['lookup_exit']=rc
 if rc==0:
  report['status']='retained';save();sys.exit(0)
 if rc!=1:raise RuntimeError('lookup error')
 # Resume the existing reservation only; xframe122 recorded no checker verdict.
 out=R/'verdicts';out.mkdir(exist_ok=False);inner=out/'inner';inner.mkdir()
 shutil.copyfile(P/'verdicts/inner'/f'{key}.json',inner/f'{key}.json')
 env=dict(os.environ,REQ=str(P/'pilot.tsv'),INNER=str(inner),CPUS='12-15',MEM='24G')
 report['guest_memory']='24G';report['status']='reserved';save()
 report['guest_exit']=call(['bash',W/'kprog/verify/run_guest.sh','1',P/'gen',out],'guest.log',env)
 rec=json.loads((out/f'{key}.json').read_text());report['load_result']=rec
 if rec['status'] not in ('accepted','refused'):raise RuntimeError('guest ended without a checker verdict; preserve existing reservation')
 report['checker_loads']=1;report['status']=rec['status'];save()
 report['add_exit']=call(['python3',T/'vindex.py','add',obj,P/'context.json',rec['status'],out/f'{key}.log.gz','xframe123'],'add.log')
 if report['add_exit']:raise RuntimeError('index add failed')
 report['vlog_exit']=call(['python3',T/'vlog.py',out/f'{key}.log.gz'],'vlog.txt')
except Exception as exc:
 report.update(status='error',error=str(exc));raise
finally:
 report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();(R/'load.finished').write_text(report['finished']+'\n')
