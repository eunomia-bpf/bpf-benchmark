import csv,hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/workspaces/kprog-raw/xpair10');W=Path('/var/tmp/kprog-worktrees/kprog-xpair10');M=Path('/workspaces/repository');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T));from vindex import request_context
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a):return subprocess.run(list(map(str,a)),text=True,capture_output=True,stdin=subprocess.DEVNULL)
rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()]
idx=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
identity={'candidate_commit':run(['git','-C',W,'rev-parse','HEAD']).stdout.strip(),'load_commit':run(['git','-C',M,'rev-parse','HEAD']).stdout.strip(),'files':{f:sha(W/'kprog/verify'/f) for f in ['gen.py','run_guest.sh','verify_guest.py','inner_shapes.py']},'verify_b_sha256':sha('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')}
assert sha(W/'kprog/verify/verify_guest.py')==sha(M/'kprog/verify/verify_guest.py')
identity['source_hashes']=json.loads((R/'candidate-source-hashes.json').read_text())
(R/'verification-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
(R/'inner').mkdir(exist_ok=True)
decisions=[];reserved=[]
for row in rows:
 key=row[0]+'-'+row[2];ret=[r for r in idx if r['request']==key and r['verdict'] in ('accepted','refused')]
 assert ret and not any(r['verdict']=='accepted' for r in ret),'Retained acceptance: stop'
 old=ret[-1];g=R/'candidate-gen'/key;info=json.loads((g/'gen.json').read_text());assert info['status']=='generated',info
 obj=g/'trusted_x86.bpf.o';art=json.loads((g/'artifacts.json').read_text());prior=json.loads(old['context'])
 prior_object=Path('/workspaces/kprog-raw/xpair9/candidate-gen')/key/'trusted_x86.bpf.o'
 comp=run(['python3',T/'bsame.py',prior_object,obj]);assert comp.returncode==0,comp.stderr
 d={'request':row[2],'key':key,'object':str(obj),'previous':old,'generation':info,'comparison':comp.stdout.strip(),'comparison_object':str(prior_object)};decisions.append(d)
 cp=R/(row[2]+'.context.json');ctx=request_context(row,art,identity['verify_b_sha256'],prior['inner_shapes']);cp.write_text(json.dumps(ctx,indent=2)+'\n');d['context']=str(cp)
 (R/'inner'/(key+'.json')).write_text(json.dumps(prior['inner_shapes'])+'\n')
 if comp.stdout.startswith('same '):d.update(status=old['verdict'],mode='retained-same',log=old['log']);continue
 q=run(['python3',T/'vindex.py','claim',obj,cp,'xpair11']);assert q.returncode in [0,1,3],q.stdout+q.stderr
 d['claim_rc']=q.returncode;d['claim']=json.loads(q.stdout)
 if q.returncode==0:d.update(status=d['claim']['verdict'],mode='retained-index',log=d['claim']['log'])
 elif q.returncode==3:d.update(status='busy',mode='deferred-claim')
 else:d.update(status='reserved',mode='changed-first-load');reserved.append(row)
 (R/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
(R/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
if reserved:
 (R/'load-requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in reserved))
 env=dict(os.environ,REQ=str(R/'load-requests.tsv'),INNER=str(R/'inner'),CPUS='8-11',VCPUS='4',MEM='16G')
 with (R/'guest.log').open('w') as log:
  p=subprocess.Popen(['bash',str(W/'kprog/verify/run_guest.sh'),'2',str(R/'candidate-gen'),str(R/'verdicts')],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
  (R/'guest.pid').write_text(str(p.pid)+'\n');rc=p.wait();(R/'guest.rc').write_text(str(rc)+'\n')
 for d in decisions:
  if d['status']!='reserved':continue
  v=json.loads((R/'verdicts'/(d['key']+'.json')).read_text());assert v['status'] in ['accepted','refused'],v
  d.update(status=v['status'],loader_result=v,log=str(R/'verdicts'/(d['key']+'.log.gz')))
  ctx=json.loads(Path(d['context']).read_text())
  for n,value in v.get('resolved_globals',{}).items():assert ctx['globals'][n]==value
  q=run(['python3',T/'vindex.py','add',d['object'],d['context'],d['status'],d['log'],'xpair11']);d['index_add']={'rc':q.returncode,'stdout':q.stdout,'stderr':q.stderr};assert q.returncode==0,q.stdout+q.stderr
  (R/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
for d in decisions:
 if 'log' in d:
  q=run(['python3',T/'vlog.py',d['log']]);d['vlog']=q.stdout.strip()
  with (R/'vlog.tsv').open('a') as f:f.write(q.stdout)
 print(d['request'],d['status'],d['mode'])
(R/'decisions.json').write_text(json.dumps(decisions,indent=2)+'\n')
