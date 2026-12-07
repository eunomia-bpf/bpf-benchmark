from pathlib import Path
import sys,subprocess,json,csv,time,hashlib,tarfile,io,collections,traceback
R=Path('/workspaces/kprog-raw/agenerr149');W=Path('/var/tmp/kprog-worktrees/kprog-agenerr149');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');sys.path.insert(0,str(T))
from vindex import request_context
BINARY=Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');BH=hashlib.sha256(BINARY.read_bytes()).hexdigest();before=json.loads((R/'before.json').read_text());rows={k:v.split('\t') for k,v in before['requests'].items()}
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def call(*args):return subprocess.run(['python3',str(T/args[0]),*map(str,args[1:])],capture_output=True,text=True,stdin=subprocess.DEVNULL)
def save():
 (R/'records.json.tmp').write_text(json.dumps(rec,indent=2)+'\n');(R/'records.json.tmp').replace(R/'records.json')
rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};jobs=json.loads((R/'jobs.json').read_text())
def collect():
 for job in jobs:
  phase=job['phase'];a=R/(phase+'-result.tar.gz')
  if not a.exists() or job.get('collected'):continue
  out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
  with tarfile.open(a) as t:
   for m in t:
    assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
    p=out/m.name;p.write_bytes(t.extractfile(m).read());p.chmod(m.mode)
  ident=json.loads((out/(phase+'-spark-identity.json')).read_text());local=json.loads((R/(phase+'-identity.json')).read_text())
  assert ident['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'))
  assert ident['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
  assert ident['verify_b_sha256']==BH and ident['verified_members']==len(local['files'])
  for n,h in ident['files'].items():assert sha(out/n)==h
  for key in job['keys']:
   x=rec[key];v=json.loads((out/(key+'.json')).read_text());assert v['status'] in ('accepted','refused','load-error');log=out/(key+'.log.gz')
   if v['status']=='load-error':
    x.update(status='load-error',log=str(log),mode='one-pre-checker-attempt',batch=phase,index_add=False,claim_remains=True);continue
   p=call('vindex.py','add',x['B'],x['context'],v['status'],log,'agenerr149');assert p.returncode==0,p.stdout+p.stderr
   x.update(status=v['status'],log=str(log),mode='one-changed-B-load',batch=phase,index=json.loads(p.stdout))
  job['collected']=True;save();(R/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n');print('collected',phase,len(job['keys']),flush=True)
def compare():
 idx=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'));prior=collections.defaultdict(list)
 for x in idx:prior[x['request']].append(x)
 for key in before['selected']:
  if key in rec and rec[key]['status']!='claim-busy':continue
  d=R/'candidate3'/key;gfile=d/'gen.json'
  if not gfile.exists():continue
  g=json.loads(gfile.read_text());x=dict(request=key,post=rows[key][2],app=rows[key][1],source_commit=g['source_commit'],verify_commit=(R/'verify-commit.txt').read_text().strip(),generation=str(gfile))
  if g['status']!='generated':x.update(status='generation-error',error=g.get('error_head',''));rec[key]=x;save();continue
  old=sorted(prior[key],key=lambda v:v['time'],reverse=True)[0];ctx0=json.loads(old['context']);b=d/'trusted_arm64.bpf.o';shape=ctx0['inner_shapes']
  inner=R/'inner';inner.mkdir(exist_ok=True);(inner/(key+'.json')).write_text(json.dumps(shape)+'\n')
  ctx=request_context(rows[key],json.loads((d/'artifacts.json').read_text()),BH,shape,ctx0['globals']);cp=R/'contexts'/(key+'.json');cp.parent.mkdir(exist_ok=True);cp.write_text(json.dumps(ctx,indent=2)+'\n')
  old_object=Path(old['object'])
  if not old_object.exists() and Path(str(old_object)+'.zst').exists():
   retained=Path('/var/tmp/kprog-tmp/agenerr149/retained.bpf.o')
   with retained.open('wb') as output:subprocess.run(['zstd','-dc',str(old_object)+'.zst'],stdout=output,check=True,stdin=subprocess.DEVNULL)
   old_object=retained
  p=call('bsame.py',old_object,b);assert p.returncode==0,p.stderr
  x.update(B=str(b),context=str(cp),previous_B=old['object'],comparison=p.stdout.strip(),previous_log=old['log'],B_sha256=sha(b),verify_b_sha256=BH)
  if p.stdout.strip().split()[0]=='same':
   x.update(status=old['verdict'],log=old['log'],mode='retained-same');rec[key]=x;save();continue
  p=call('vindex.py','claim',b,cp,'agenerr149');x['claim_rc']=p.returncode;x['claim']=p.stdout.strip()
  if p.returncode==0:
   v=json.loads(p.stdout);x.update(status=v['verdict'],log=v['log'],mode='retained-index',index=v)
  elif p.returncode==1:x.update(status='claimed-for-first-load')
  elif p.returncode==3:x.update(status='claim-busy')
  else:raise RuntimeError(p.stdout+p.stderr)
  rec[key]=x;save()
def package():
 pending=[k for k,x in rec.items() if x['status']=='claimed-for-first-load' and 'batch' not in x]
 for start in range(0,len(pending),2):
  keys=pending[start:start+2];phase='agenerr149-%03d'%len(jobs);files={}
  def add(p,name=None):
   p=Path(p);files[name or str(p.relative_to('/workspaces'))]=(p.read_bytes(),0o755 if p.name=='verify-b' else 0o644)
  for key in keys:
   d=R/'candidate3'/key
   for n in ('gen.json','artifacts.json','trusted_arm64.bpf.o','trusted_arm64.proof.o'):add(d/n)
   for n in rows[key][4:6]:add(n)
   add(R/'inner'/(key+'.json'),'kprog-raw/verify-arm64-20261202/inner/'+key+'.json')
  req=R/(phase+'.tsv');req.write_text(''.join('\t'.join(rows[k])+'\n' for k in keys));add(req)
  add(W/'kprog/verify/verify_guest.py','repository/kprog/verify/verify_guest.py');add(BINARY)
  ident=dict(phase=phase,keys=keys,source_commit=(R/'source-commit.txt').read_text().strip(),verify_commit=(R/'verify-commit.txt').read_text().strip(),files={n:hashlib.sha256(d).hexdigest() for n,(d,m) in files.items()})
  ip=R/(phase+'-identity.json');ip.write_text(json.dumps(ident,indent=2)+'\n');add(ip)
  a=R/(phase+'-input.tar.gz')
  with tarfile.open(str(a)+'.tmp','w:gz') as t:
   for name,(data,mode) in files.items():
    m=tarfile.TarInfo(name);m.size=len(data);m.mode=mode;t.addfile(m,io.BytesIO(data))
  Path(str(a)+'.tmp').replace(a)
  jobs.append(dict(phase=phase,keys=keys,host=1+len(jobs)%2))
  for k in keys:rec[k]['batch']=phase
  save();(R/'jobs.json.tmp').write_text(json.dumps(jobs,indent=2)+'\n');(R/'jobs.json.tmp').replace(R/'jobs.json');print('packaged',phase,len(keys),flush=True)
if '--collect' in sys.argv:
 collect()

else: compare();package();(R/'schedule.done').write_text('complete\n')
