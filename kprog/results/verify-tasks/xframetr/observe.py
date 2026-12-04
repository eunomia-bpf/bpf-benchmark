import csv,json,subprocess,pathlib,sys,time,hashlib,os,datetime
from collections import Counter
R=pathlib.Path('/workspaces/kprog-raw/xframetr')
W=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xframetr')
M=pathlib.Path('/workspaces/repository')
T=pathlib.Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0,str(T))
from vindex import request_context
rows={r[2]:r for r in [l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()]}
before={r['post']:r for r in json.loads((R/'before.json').read_text())}
D=R/'decisions';D.mkdir(exist_ok=True)
C=R/'contexts';C.mkdir(exist_ok=True)
identity=dict(commit=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip(),
 files={n:hashlib.sha256((W/'kprog/verify'/n).read_bytes()).hexdigest() for n in ['verify_guest.py','run_guest.sh','inner_shapes.py','verify_b.cpp']},
 verify_b_sha256=hashlib.sha256(pathlib.Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest(),
 kernel_sha256=hashlib.sha256(pathlib.Path('/workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage').read_bytes()).hexdigest())
(R/'verification-identity.json').write_text(json.dumps(identity,indent=2))
def index(op,d,*a):
 p=subprocess.run(['python3',str(T/'vindex.py'),op,d['B'],d['context'],*a],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 with (R/'index-operations.jsonl').open('a') as f:f.write(json.dumps(dict(post=d['post'],op=op,rc=p.returncode,stdout=p.stdout,stderr=p.stderr))+'\n')
 if p.returncode not in [0,1,3]:raise RuntimeError(p.stdout+p.stderr)
 return p.returncode,json.loads(p.stdout)
def save(d):
 (D/(d['post']+'.json')).write_text(json.dumps(d,indent=2))
def check():
 for n,h in identity['files'].items():
  assert hashlib.sha256((M/'kprog/verify'/n).read_bytes()).hexdigest()==h,'shared guest source changed: '+n
def collect(batch,out):
 for d in batch:
  p=out/(d['key']+'.json')
  if not p.exists():d['status']='unresolved-load';save(d);continue
  v=json.loads(p.read_text());d['loader_json']=str(p)
  d['status']=v['status'];d['verifier_log']=str(out/(d['key']+'.log.gz'))
  if v['status'] in ['accepted','refused']:
   ctx=json.loads(pathlib.Path(d['context']).read_text())
   for n,value in v.get('resolved_globals',{}).items():assert ctx['globals'][n]==value
   with (R/'after-vlog.tsv').open('a') as f:subprocess.run(['python3',str(T/'vlog.py'),d['verifier_log']],stdout=f,stdin=subprocess.DEVNULL,check=True)
   rc,hit=index('add',d,v['status'],d['verifier_log'],'xframetr');assert rc==0
   d['index_added']=hit
  save(d)
while True:
 batch=[]
 for post,row in rows.items():
  if (D/(post+'.json')).exists():continue
  key=row[0]+'-'+post;g=R/'gen'/key
  if not (g/'gen.json').exists():continue
  gj=json.loads((g/'gen.json').read_text())
  d=dict(post=post,key=key,app=row[1],generation=gj,verify_commit=identity['commit'])
  if gj['status']!='generated':d.update(status='generation-error',error=gj['error']);save(d);continue
  obj=g/'trusted_x86.bpf.o';old=before[post]
  d['B']=str(obj);d['old_B']=old['B']
  p=subprocess.run(['python3',str(T/'bsame.py'),old['B'],str(obj)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
  assert p.returncode in [0,1],p.stdout+p.stderr
  d['comparison']=p.stdout.strip()
  oldctx=json.loads(pathlib.Path(old['context']).read_text())
  ctx=request_context(row,json.loads((g/'artifacts.json').read_text()),identity['verify_b_sha256'],oldctx['inner_shapes'],oldctx['globals'])
  cp=C/(key+'.json');cp.write_text(json.dumps(ctx,indent=2));d['context']=str(cp)
  if p.stdout.startswith("same "):
   d.update(status=old['status'],mode='same-retained',verifier_log=old['verifier_log']);save(d);continue
  rc,hit=index('claim',d,'xframetr')
  if rc==0:d.update(status=hit['verdict'],mode='index-retained',verifier_log=hit['log'],index_retained=hit);save(d)
  elif rc==3:d.update(status='deferred-claim',mode='deferred',claim=hit);save(d)
  else:d.update(status='claimed',mode='first-load',claim=hit);save(d);batch.append(d)
 if batch:
  stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
  req=R/('load-'+stamp+'.tsv');req.write_text(''.join('\t'.join(rows[d['post']])+'\n' for d in batch))
  out=R/('verdicts-'+stamp);out.mkdir()
  inner=out/'inner';inner.mkdir()
  for d in batch:
   ctx=json.loads(pathlib.Path(d['context']).read_text());(inner/(d['key']+'.json')).write_text(json.dumps(ctx['inner_shapes']))
  check()
  env=dict(os.environ,REQ=str(req),INNER=str(inner),CPUS='8-19',VCPUS='2',MEM='4G')
  with (R/('guest-'+stamp+'.log')).open('w') as f:
   p=subprocess.Popen(['bash',str(W/'kprog/verify/run_guest.sh'),'2',str(R/'gen'),str(out)],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=env)
   (R/'guest.pid').write_text(str(p.pid))
   rc=p.wait()
  collect(batch,out)
  print(stamp,'loaded',len(batch),'guest rc',rc,flush=True)
 ds=[json.loads(p.read_text()) for p in D.glob('*.json')]
 (R/'progress.json').write_text(json.dumps(dict(done=len(ds),total=len(rows),counts=Counter(d['status'] for d in ds)),indent=2))
 print('progress',len(ds),dict(Counter(d['status'] for d in ds)),flush=True)
 if (R/'generation.rc').exists() and len(ds)==len(rows):break
 time.sleep(15)
(R/'observation-end.txt').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat())
