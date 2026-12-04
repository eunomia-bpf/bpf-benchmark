from pathlib import Path
from collections import Counter
import json,subprocess,datetime,os,hashlib,time,sys
R=Path('/workspaces/kprog-raw/xcensus18');W=Path('/var/tmp/kprog-worktrees/kprog-xcensus18load');M=Path('/workspaces/repository');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
I=json.loads((R/'verification-identity.json').read_text());rows={l.split('\t')[2]:l for l in (R/'requests.tsv').read_text().splitlines()}
def stamp():return datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
def append(file,obj):
 with (R/file).open('a') as f:f.write(json.dumps(obj)+'\n');f.flush();os.fsync(f.fileno())
def save(p,d):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2));os.replace(tmp,p)
def check():
 for name,h in I['files'].items():
  assert hashlib.sha256((M/'kprog/verify'/name).read_bytes()).hexdigest()==h,'verification tool changed: '+name
 assert hashlib.sha256(Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b').read_bytes()).hexdigest()==I['verify_b_sha256']
 assert hashlib.sha256(Path('/workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage').read_bytes()).hexdigest()==I['kernel_sha256']
def call(op,d,*args):
 p=subprocess.run(['python3',str(T/'vindex.py'),op,d['object'],d['context'],*args],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 append('vindex-operations.jsonl',dict(time=stamp(),post=d['post'],op=op,rc=p.returncode,stdout=p.stdout,stderr=p.stderr))
 if p.returncode==2 or p.returncode not in (0,1,3):raise RuntimeError(p.stdout+p.stderr)
 return p.returncode,json.loads(p.stdout)
def reuse(d,hit):d.update(status=hit['verdict'],mode='retained-index',verifier_log=hit['log'],loaded_object=hit['object'],vindex_lookup=hit)
check()
subprocess.run(['python3',str(R/'retain.py')],stdin=subprocess.DEVNULL,check=True)
D=R/'decisions';attempted=set()
for p in R.glob('load-attempts.jsonl'):
 for l in p.read_text().splitlines():attempted.add(json.loads(l)['key'])
selected=[]
for p in sorted(D.glob('*.json')):
 d=json.loads(p.read_text())
 if d['status']!='pending-load':continue
 if d['key'] in attempted:raise RuntimeError('reconcile prior first-load attempt: '+d['post'])
 rc,hit=call('claim',d,'xcensus18')
 if rc==0:reuse(d,hit);save(p,d)
 elif rc==1:selected.append(d);d['claim']=hit;save(p,d)
 elif rc==3:d['deferred_claim']=hit;save(p,d)
print('reserved',len(selected),'new B',flush=True)
if selected:
 s=stamp();req=R/('load-'+s+'.tsv');out=R/('verdicts-'+s);out.mkdir();req.write_text(''.join(rows[d['post']]+'\n' for d in selected))
 rec=dict(verify_commit=I['commit'],identity=I,source_commit=(R/'source-commit.txt').read_text().strip(),request_file=str(req),generation_dir=str(R/'gen'),verdict_dir=str(out),start=s)
 (R/('load-tools-'+s+'.json')).write_text(json.dumps(rec,indent=2))
 for d in selected:append('load-attempts.jsonl',dict(key=d['key'],post=d['post'],source_commit=d['source_commit'],object=d['object'],context=d['context'],verdict_dir=str(out),verify_commit=I['commit'],time=s))
 env=dict(os.environ,REQ=str(req),INNER=str(R/'inner'),MEM='4G',VCPUS='4',CPUS='8-19')
 check()
 processed=set()
 def collect():
  for d in selected:
   if d['key'] in processed:continue
   vp=out/(d['key']+'.json');dp=D/(d['key']+'.json')
   if not vp.exists():continue
   try:v=json.loads(vp.read_text())
   except json.JSONDecodeError:continue
   d['loader_json']=str(vp)
   if v['status'] not in ('accepted','refused'):
    d.update(status=v['status'],error=v.get('error',''),verdict_dir=str(out));save(dp,d);processed.add(d['key']);continue
   cp=Path(d['context']);ctx=json.loads(cp.read_text())
   for name,value in v.get('resolved_globals',{}).items():assert ctx['globals'][name]==value
   log=out/(d['key']+'.log.gz')
   with (R/('vlog-'+s+'.tsv')).open('a') as f:subprocess.run(['python3',str(T/'vlog.py'),str(log)],stdin=subprocess.DEVNULL,stdout=f,check=True)
   rc,hit=call('add',d,v['status'],str(log),'xcensus18');assert rc==0
   d.update(status=v['status'],mode='first-load',verifier_log=str(log),loaded_object=d['object'],verify_commit=I['commit']);save(dp,d);processed.add(d['key'])
 with (R/('guest-'+s+'.log')).open('w') as f:
  p=subprocess.Popen(['bash',str(W/'kprog/verify/run_guest.sh'),'4',str(R/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  (R/'guest-launch.pid').write_text(str(p.pid)+'\n')
  while p.poll() is None:collect();time.sleep(3)
  collect()
 rec.update(guest_rc=p.returncode,end=stamp());check();(R/('load-tools-'+s+'.json')).write_text(json.dumps(rec,indent=2))
 for d in selected:
  if d['key'] not in processed:d.update(status='load-unresolved',error='claimed first load has no result',verdict_dir=str(out));save(D/(d['key']+'.json'),d)
# Duplicate candidates, and keys completed by another task while the guest ran, now reuse their first verdict.
for dp in D.glob('*.json'):
 d=json.loads(dp.read_text())
 if d['status']!='pending-load':continue
 rc,hit=call('lookup',d)
 if rc==0:reuse(d,hit);save(dp,d)
print('completed',dict(Counter(json.loads(p.read_text())['status'] for p in D.glob('*.json'))),flush=True)
