from pathlib import Path
import collections,datetime,hashlib,json,os,subprocess,time
V=Path('/workspaces/kprog-raw/verify-arm64-20261202')
rows=[l.split('\t') for l in (V/'requests.tsv').read_text().splitlines() if l.split('\t')[3]]
def key(r):return r[0]+'-'+r[2]
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def git(*args):return subprocess.check_output(['git',*args],text=True,stdin=subprocess.DEVNULL).strip()
def event(j):
 j['utc']=stamp()
 with (V/'arm64-baseline-load-receipts.jsonl').open('a') as f:f.write(json.dumps(j)+'\n')
pending=[r for r in rows if not (V/'verdicts-head'/(key(r)+'.json')).exists()]
(V/'arm64-baseline-entry-counts.json').write_text(json.dumps({'utc':stamp(),'apps':{app:dict(collections.Counter(json.loads(p.read_text())['status'] for p in (V/'verdicts-head').glob('*.json') if json.loads(p.read_text())['app']==app)) for app in dict.fromkeys(r[1] for r in rows)}},indent=2)+'\n')
queue=[]
for app in ['bcc','cilium','katran','otel']:
 rs=[r for r in pending if r[1]==app]
 if rs:queue.append((app,rs))
tracee=[r for r in pending if r[1]=='tracee']
for i in range(3):
 if tracee[i::3]:queue.append(('tracee-'+str(i),tracee[i::3]))
assert sum(len(rs) for _,rs in queue)==len(pending)
children={}
while queue or children:
 for cpu,(p,name,rs) in list(children.items()):
  if p.poll() is None:continue
  missing=[key(r) for r in rs if not (V/'verdicts-head'/(key(r)+'.json')).exists()]
  event({'event':'finish','batch':name,'pid':p.pid,'exit_code':p.returncode,'missing':missing})
  if missing or p.returncode:raise RuntimeError((name,p.returncode,missing))
  print('finished',name,len(rs),flush=True);del children[cpu]
 for cpu in [16,18,19]:
  if cpu in children or not queue:continue
  name,rs=queue.pop(0)
  assert not git('diff','HEAD','--','kprog/verify')
  tool=git('log','-1','--format=%H','--','kprog/verify')
  blobs={p:git('hash-object',p) for p in ['kprog/verify/verify_guest.py','kprog/verify/run_guest_arm64.sh','kprog/verify/verify-init-arm64']}
  req=V/'split'/('baseline-completion-'+name+'.tsv');req.write_text(''.join('\t'.join(r)+'\n' for r in rs))
  env=dict(os.environ,REQ=str(req),CPUS=str(cpu),VCPUS='1',MEM='2G')
  log=V/('baseline-completion-'+name+'.log')
  with log.open('wb') as f:
   p=subprocess.Popen(['sh','kprog/verify/run_guest_arm64.sh','2',str(V/'gen-head'),str(V/'verdicts-head')],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
  children[cpu]=(p,name,rs)
  event({'event':'start','batch':name,'pid':p.pid,'cpu':cpu,'keys':[key(r) for r in rs],'verify_commit':tool,'verify_blobs':blobs,'verify_b_sha256':hashlib.sha256((V/'bin/verify-b').read_bytes()).hexdigest(),'head':git('rev-parse','HEAD')})
  print('started',name,'pid',p.pid,'cpu',cpu,'requests',len(rs),'verify',tool,flush=True)
 time.sleep(5)
print('baseline loading complete',flush=True)
