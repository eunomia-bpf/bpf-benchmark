from pathlib import Path
import os,sys,json,subprocess,time,signal,hashlib,datetime,csv
sys.path.insert(0,'/workspaces/.agent-state/kprog-lanes/coordinator/tools')
import vindex
R=Path('/workspaces/kprog-raw/xframe21');W=Path('/var/tmp/kprog-worktrees/kprog-xframe');M=Path('/workspaces/repository')
pg=int((R/'generate.pid').read_text());old=json.loads(Path('/workspaces/kprog-raw/xframe17/compact5/retained-index.json').read_text())
for line in (R/'pilots.tsv').read_text().splitlines():
 row=line.split('\t');run,app,post=row[:3];key=run+'-'+post;dst=R/'gen'/key
 while not (dst/'gen.json').exists():
  if (R/'generate.exit').exists():raise RuntimeError('generation ended without '+post)
  time.sleep(1)
 g=json.loads((dst/'gen.json').read_text())
 if g['status']!='generated':print(post,'generation-error',flush=True);continue
 rec=dict(post=post,key=key,time=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=g)
 done=R/(post+'-comparison.json')
 if done.exists():raise RuntimeError('existing comparison; review before resuming '+post)
 obj=dst/'trusted_x86.bpf.o';candidates=[]
 with vindex.INDEX.open() as f:
  candidates=[dict(object=x['object'],verdict=x['verdict'],log=x['log'],time=x['time']) for x in csv.DictReader(f,delimiter='\t') if x['request']==key]
 candidates.sort(key=lambda x:x['time'],reverse=True)
 candidates += [dict(object=str(Path('/workspaces/kprog-raw/xframe17/compact5/gen')/key/'trusted_x86.bpf.o'),verdict='refused',log=str(Path('/workspaces/kprog-raw/xframe17/compact5/verdicts')/(key+'.log.gz')))]
 candidates += [dict(object=x['object'],verdict=x['status'],log=x['verifier_log']) for x in sorted(old,key=lambda x:x['mtime'],reverse=True) if x['post']==post]
 rec['comparisons']=[];match=None
 for c in candidates:
  p=Path(c['object'])
  if not p.exists() and not Path(str(p)+'.zst').exists():continue
  q=subprocess.run(['python3',str(vindex.BSAME),str(p),str(obj)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
  rec['comparisons'].append(dict(retained=c,result=q.stdout.strip(),rc=q.returncode))
  if q.returncode!=0:raise RuntimeError(q.stderr)
  if q.stdout.startswith('same '):match=c;break
 if match:
  rec.update(mode='same',retained=match);done.write_text(json.dumps(rec,indent=2));print(post,'same',match['verdict'],flush=True);continue
 art=json.loads((dst/'artifacts.json').read_text());shape=Path('/workspaces/kprog-raw/verify-baseline-20261202/inner')/(key+'.json')
 shapes=json.loads(shape.read_text()) if shape.exists() else {}
 binary=Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b');bh=hashlib.sha256(binary.read_bytes()).hexdigest()
 ctx=vindex.request_context(row,art,bh,shapes);cp=R/(post+'-context.json');cp.write_text(json.dumps(ctx,indent=2))
 q=subprocess.run(['python3',vindex.__file__,'lookup',str(obj),str(cp)],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (R/(post+'-lookup.json')).write_text(q.stdout+q.stderr)
 if q.returncode==0:
  rec.update(mode='index',retained=json.loads(q.stdout));done.write_text(json.dumps(rec,indent=2));print(post,'index',flush=True);continue
 if q.returncode!=1:raise RuntimeError(q.stdout+q.stderr)
 q=subprocess.run(['python3',vindex.__file__,'claim',str(obj),str(cp),'xframe21'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
 (R/(post+'-claim.json')).write_text(q.stdout+q.stderr)
 if q.returncode in (0,3):
  rec.update(mode='index' if q.returncode==0 else 'deferred',retained=json.loads(q.stdout));done.write_text(json.dumps(rec,indent=2));print(post,rec['mode'],flush=True);continue
 if q.returncode!=1:raise RuntimeError(q.stdout+q.stderr)
 paused=False
 try:
  try:os.killpg(pg,signal.SIGSTOP);paused=True
  except ProcessLookupError:pass
  req=R/(post+'-load.tsv');req.write_text(line+'\n');out=R/'verdicts';out.mkdir(exist_ok=True)
  paths=[W/'kprog/verify/run_guest.sh',M/'kprog/verify/verify_guest.py',M/'kprog/verify/verify_b.cpp']
  hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
  rec.update(mode='first-load',verify_commit=subprocess.check_output(['git','-C',str(M),'log','-1','--format=%H','--','kprog/verify'],text=True).strip(),verify_hashes=hashes)
  (R/(post+'-attempt.json')).write_text(json.dumps(rec,indent=2))
  env=dict(os.environ,REQ=str(req),INNER='/workspaces/kprog-raw/verify-baseline-20261202/inner',MEM='3G',VCPUS='1',CPUS='8-19')
  with (R/(post+'-guest.log')).open('w') as f:q=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'1',str(R/'gen'),str(out)],env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
  rec['guest_rc']=q.returncode
  assert hashes=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},'verification source changed'
  assert bh==hashlib.sha256(binary.read_bytes()).hexdigest(),'verify binary changed'
  vr=json.loads((out/(key+'.json')).read_text());rec['verdict']=vr;log=out/(key+'.log.gz')
  if vr['status'] in ('accepted','refused'):
   q=subprocess.run(['python3',vindex.__file__,'add',str(obj),str(cp),vr['status'],str(log),'xframe21'],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
   (R/(post+'-index-after.json')).write_text(q.stdout)
   q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(log)],capture_output=True,text=True,stdin=subprocess.DEVNULL,check=True)
   with (R/'vlog-summary.tsv').open('a') as f:f.write(q.stdout)
   print(q.stdout.strip(),flush=True)
  done.write_text(json.dumps(rec,indent=2))
 finally:
  if paused:
   try:os.killpg(pg,signal.SIGCONT)
   except ProcessLookupError:pass
(R/'load.exit').write_text('0\n')
