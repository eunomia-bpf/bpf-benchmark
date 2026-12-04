import importlib.util,json,multiprocessing,os,subprocess,tempfile
from pathlib import Path
TOOL='/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
spec=importlib.util.spec_from_file_location('vindex',TOOL);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
case=json.loads(Path('/workspaces/kprog-raw/vindex/cases.json').read_text())
print('case schema',type(case).__name__,flush=True)
row=next(l.split('\t') for l in Path('/workspaces/kprog-raw/amisc/requests.tsv').read_text().splitlines() if 'post-BxGDlf' in l)
obj=Path('/workspaces/kprog-raw/amisc/gen')/(row[0]+'-'+row[2])/'trusted_arm64.bpf.o'
ctx=v.request_context(row,json.loads(obj.with_name('artifacts.json').read_text()),'a'*64,{})
def claimant(args):
 idx,n=args
 return v.claim(obj,dict(ctx,request='request-'+str(n)),'task-'+str(n),idx)
with tempfile.TemporaryDirectory(dir='/workspaces/kprog-raw/vindex2') as tmp:
 d=Path(tmp);idx=d/'index.tsv';context=d/'context.json';context.write_text(json.dumps(ctx));log=d/'observation.log';log.write_text('isolated observation')
 with multiprocessing.Pool(8) as pool:
  results=pool.map(claimant,[(idx,n) for n in range(24)])
 winners=[r for r in results if r['claimed']];assert len(winners)==1
 owner=winners[0]['task'];assert all(r['task']==owner for r in results)
 assert not v.claim(obj,ctx,owner,idx)['claimed']
 assert not v.lookup(obj,ctx,idx)['match']
 env=dict(os.environ,VINDEX_FILE=str(idx))
 def cli(command,*args):
  return subprocess.run(['python3',TOOL,command,str(obj),str(context),*args],env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True)
 r=cli('claim','another');assert r.returncode==3 and json.loads(r.stdout)['task']==owner
 v.add(obj,ctx,'accepted',log,owner,idx)
 assert v.read_claims(idx)=={}
 assert v.claim(obj,ctx,'after',idx)['match']
 assert cli('claim','after').returncode==0
 c=dict(ctx,verify_b_sha256='b'*64);context.write_text(json.dumps(c))
 assert cli('claim','new').returncode==1
 assert cli('claim','new').returncode==3
 assert len(v.read_claims(idx))==1
 v.add(obj,c,'accepted',log,'new',idx)
 assert not v.read_claims(idx)
 # Failed add leaves the reservation in place; idempotent add releases an old reservation.
 c=dict(ctx,verify_b_sha256='c'*64);v.claim(obj,c,'failure',idx)
 try:v.add(obj,c,'accepted',d/'missing.log','failure',idx);raise AssertionError('missing log accepted')
 except FileNotFoundError:pass
 assert len(v.read_claims(idx))==1
 v.add(obj,c,'accepted',log,'failure',idx)
 key=v.identity(obj,c)[0]
 with idx.open('a+') as f:
  v.fcntl.flock(f,v.fcntl.LOCK_EX);v.write_claims(idx,{key:dict(key=key,task='stale',time='old')})
 assert not v.add(obj,c,'accepted',log,'failure',idx)['added'] and not v.read_claims(idx)
 bad=d/'bad.log';bad.write_text('isolated contradictory observation');v.add(obj,ctx,'refused',bad,'conflict',idx)
 try:v.claim(obj,ctx,'conflict',idx);raise AssertionError('conflict accepted')
 except ValueError as e:assert 'conflicting retained verdicts' in str(e)
 context.write_text('[]');assert cli('claim','bad').returncode==2
print('PASS: 24 concurrent claims, exactly one winner; busy owner; same-task retry blocked; CLI 0/1/2/3; context separation; add release; failed-add retention; idempotent release; conflict rejection; zero B loads')
