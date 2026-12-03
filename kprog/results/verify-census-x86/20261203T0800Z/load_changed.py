from pathlib import Path
import csv,json,hashlib,subprocess,os,time,datetime
R=Path('/workspaces/kprog-raw/xcensus8');W=Path('/var/tmp/kprog-worktrees/kprog-xcensus8');M=Path('/workspaces/repository')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=[x.split('\t') for x in (R/'requests.tsv').read_text().splitlines()]
key=lambda r:r[0]+'-'+r[2]
retained={}
for x in csv.DictReader(open(M/'kprog/results/verify-census-x86/20261203T0600Z/verdicts.tsv'),delimiter='\t'):
 if x['B_sha256'] and x['loader_json']:
  retained.setdefault((x['run'],x['post']),[]).append(dict(B_sha256=x['B_sha256'],loader_json=x['loader_json'],verifier_log=x['verifier_log'],verify_commit=x['verify_commit'],gen_json=x['gen_json']))
for line in (M/'kprog/results/verify-tasks/xcensus6/points.jsonl').read_text().splitlines():
 x=json.loads(line)
 if x['phase'].startswith('point-'):continue
 g=x['generation']
 retained.setdefault((g['run'],g['post']),[]).insert(0,dict(B_sha256=x['B_sha256'],loader_json=x['loader_record'],verifier_log=x['loader_log'],verify_commit=x['verification_tool_commit'],gen_json=x['generation_record']))
for line in Path('/workspaces/kprog-raw/xcensus7/decisions.jsonl').read_text().splitlines():
 x=json.loads(line)
 if x['mode'] in ('new-load','byte-identical') and Path(x['loader_json']).exists():
  g=json.loads(Path(x.get('current_gen_json') or x['gen_json']).read_text())
  retained.setdefault((g['run'],g['post']),[]).insert(0,dict(B_sha256=x['B_sha256'],loader_json=x['loader_json'],verifier_log=x['verifier_log'],verify_commit=x['verify_commit'],gen_json=x.get('current_gen_json') or x['gen_json']))
(R/'verdicts').mkdir(exist_ok=True)
decisions={}
if (R/'decisions.jsonl').exists():
 decisions={x['key']:x for x in map(json.loads,(R/'decisions.jsonl').read_text().splitlines())}
def record(x):
 decisions[x['key']]=x
 with (R/'decisions.jsonl').open('a') as f:f.write(json.dumps(x,sort_keys=True)+'\n')
def utility_commit():return subprocess.check_output(['git','-C',str(M),'log','-1','--format=%H','--','kprog/verify'],text=True).strip()
roundno=max([int(p.stem.split('-')[1]) for p in R.glob('changed-*.tsv')] or [0])
while True:
 ready=[]
 for row in rows:
  k=key(row)
  if k in decisions:continue
  if not row[3]:record(dict(key=k,post=row[2],mode='without-P'));continue
  gj=R/'gen'/k/'gen.json'
  if not gj.exists():continue
  try:g=json.loads(gj.read_text())
  except json.JSONDecodeError:continue
  if g['status']!='generated':record(dict(key=k,post=row[2],mode='generation-error',gen_json=str(gj)));continue
  digest=sha(gj.parent/'trusted_x86.bpf.o')
  match=next((x for x in retained.get((row[0],row[2]),[]) if x['B_sha256']==digest),None)
  if match:
   record(dict(key=k,post=row[2],mode='byte-identical',**match,retained_gen_json=match['gen_json'],current_gen_json=str(gj)))
  else:ready.append(row)
 if ready:
  roundno+=1
  req=R/f'changed-{roundno:03d}.tsv';req.write_text(''.join('\t'.join(x)+'\n' for x in ready))
  with (R/'load-attempted.txt').open('a') as f:f.write(''.join(key(x)+'\n' for x in ready))
  before=utility_commit()
  env=dict(os.environ,REQ=str(req),INNER='/workspaces/kprog-raw/verify-baseline-20261202/inner',MEM='3G',CPUS='8-9',VCPUS='2')
  print(datetime.datetime.now(datetime.timezone.utc).isoformat(),'load batch',roundno,len(ready),'utility',before,flush=True)
  with (R/f'guest-{roundno:03d}.log').open('w') as out:
   p=subprocess.run(['bash',str(W/'kprog/verify/run_guest.sh'),'2',str(R/'gen'),str(R/'verdicts')],env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT)
  after=utility_commit()
  logs=[]
  for row in ready:
   k=key(row);v=R/'verdicts'/f'{k}.json';log=R/'verdicts'/f'{k}.log.gz'
   record(dict(key=k,post=row[2],mode='new-load' if v.exists() else 'load-attempt-no-verdict',current_gen_json=str(R/'gen'/k/'gen.json'),loader_json=str(v),verifier_log=str(log),verify_commit=before,verify_commit_end=after,guest_rc=p.returncode,B_sha256=sha(R/'gen'/k/'trusted_x86.bpf.o')))
   if log.exists():logs.append(str(log))
  if logs:
   with (R/'vlog-summary.tsv').open('a') as out:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*logs],stdin=subprocess.DEVNULL,stdout=out,check=True)
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),'decided',len(decisions),'of',len(rows),flush=True)
 if (R/'generation.rc').exists():
  if len(decisions)==len(rows):
   (R/'loads.complete').write_text(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n');break
  missing=[key(x) for x in rows if key(x) not in decisions]
  (R/'missing-generation.txt').write_text('\n'.join(missing)+'\n');break
 time.sleep(20)
