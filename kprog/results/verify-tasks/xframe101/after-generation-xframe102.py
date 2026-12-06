from pathlib import Path
import csv,datetime,gzip,hashlib,json,re,resource,shutil,subprocess,sys,time
R=Path('/workspaces/kprog-raw/xframe101')
W=Path('/var/tmp/kprog-worktrees/kprog-xframe101')
T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
S=Path('/var/tmp/kprog-tmp/xframe101/finish-xframe102');S.mkdir(parents=True,exist_ok=True)
report={'task':'xframe102','request':'post-0s9h2j','checker_loads':0,'started':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 (R/'finish-xframe102.json').write_text(json.dumps(report,indent=2)+'\n')
def generation_limit():
 resource.setrlimit(resource.RLIMIT_AS,(6291456*1024,6291456*1024))
def call(args,log,env=None):
 with (R/log).open('w') as stream:
  q=subprocess.run([str(x) for x in args],stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,env=env,preexec_fn=generation_limit if str(args[0])=='llc-18' else None)
 return q.returncode
try:
 row=(R/'requests.tsv').read_text().splitlines()[0].split('\t');key=row[0]+'-'+row[2];g=R/'gen'/key
 gen=json.loads((g/'gen.json').read_text());report['generation']=gen
 if gen['status']!='generated':raise RuntimeError('generation did not produce B')
 new=g/'trusted_x86.bpf.o'
 candidates=json.loads((R/'retained-candidates.json').read_text())
 old=Path(max(candidates,key=lambda x:x[0])[1]);report['old_object']=str(old)
 rc=call(['python3',T/'bsame.py',old,new],'bsame-xframe102.log')
 comp=(R/'bsame-xframe102.log').read_text().strip();report.update(comparison=comp,comparison_exit=rc)
 if rc or not (comp.startswith('same ') or comp.startswith('different:')):raise RuntimeError('comparison failed')
 if comp.startswith('same '):report['status']='same';save();sys.exit(0)
 packed=R/'mir'/key/'trusted_x86.bpf.packed.mir.gz';source=S/'candidate.packed.mir';layout=S/'candidate.layout.mir'
 with gzip.open(packed,'rb') as src,source.open('wb') as dst:shutil.copyfileobj(src,dst)
 rc=call(['llc-18','-O1','-march=bpf','-mcpu=v4','-bpf-stack-size=4096','-start-before=prologepilog','-stop-after=prologepilog',source,'-o',layout],'layout-xframe102.log')
 report['layout_exit']=rc
 if rc:raise RuntimeError('layout measurement failed')
 with layout.open() as stream:frames=[int(m[1]) for line in stream if (m:=re.match(r'  stackSize: +(\d+)',line))]
 if not frames:raise RuntimeError('no frame sizes in layout')
 report.update(frames=frames,rounded_chain=sum((x+31)//32*32 for x in frames))
 source.unlink();layout.unlink()
 if report['rounded_chain']>512:report['status']='frame exceeds 512 bytes';save();sys.exit(0)
 out=R/'load-xframe102';out.mkdir(exist_ok=False);inner=out/'inner'
 rc=call(['python3',W/'kprog/verify/inner_shapes.py',R/'requests.tsv',inner],'inner-xframe102.log')
 if rc:raise RuntimeError('inner shape preparation failed')
 sys.path.insert(0,str(T));from vindex import request_context
 art=json.loads((g/'artifacts.json').read_text());md=json.loads(Path(row[5]).read_text())
 if 'LINUX_KERNEL_VERSION' not in md.get('globals',{}) and any(m['name']=='LINUX_KERNEL_VERSION' for m in md['maps']):raise RuntimeError('resolve kernel version before claim')
 binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
 context=request_context(row,art,hashlib.sha256(binary.read_bytes()).hexdigest(),json.loads((inner/(key+'.json')).read_text()))
 cp=R/'context-xframe102.json';cp.write_text(json.dumps(context,indent=2)+'\n')
 report['verify_source_commit']=subprocess.check_output(['git','-C','/workspaces/repository','log','-1','--format=%H','--','kprog/verify/verify_guest.py'],text=True,stdin=subprocess.DEVNULL).strip()
 report['verify_guest_sha256']=hashlib.sha256(Path('/workspaces/repository/kprog/verify/verify_guest.py').read_bytes()).hexdigest()
 rc=call(['python3',T/'vindex.py','claim',new,cp,'xframe102'],'claim-xframe102.log');report['claim_exit']=rc
 if rc in (0,3):report['status']='retained' if rc==0 else 'busy';save();sys.exit(0)
 if rc!=1:raise RuntimeError('claim input/index error')
 report['status']='reserved';save()
 import os
 env=dict(os.environ,REQ=str(R/'requests.tsv'),INNER=str(inner),CPUS='8-11')
 rc=call(['bash',W/'kprog/verify/run_guest.sh','1',R/'gen',out],'guest-xframe102.log',env)
 report['guest_exit']=rc
 rec=json.loads((out/(key+'.json')).read_text());report['load_result']=rec
 if rec['status'] not in ('accepted','refused'):raise RuntimeError('guest ended without a checker verdict; preserve claim')
 report['checker_loads']=1
 rc=call(['python3',T/'vindex.py','add',new,cp,rec['status'],out/(key+'.log.gz'),'xframe102'],'add-xframe102.log')
 report['add_exit']=rc
 if rc:raise RuntimeError('index add failed; preserve claim')
 report['status']=rec['status'];save()
except Exception as exc:
 report['status']='error';report['error']=str(exc);save();raise
finally:
 report['finished']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
 print(json.dumps({k:v for k,v in report.items() if k in ('status','checker_loads','frames','rounded_chain','claim_exit','error')}),flush=True)
