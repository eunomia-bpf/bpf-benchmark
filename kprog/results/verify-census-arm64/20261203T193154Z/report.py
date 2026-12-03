from pathlib import Path
import csv,copy,datetime,gzip,hashlib,json,subprocess,tarfile,collections,time,re,shutil
R=Path('/workspaces/kprog-raw/acensus2/acensus22');ROOT=Path('/workspaces/repository');B=json.loads((R/'before.json').read_text());old=B['rows'];rows=copy.deepcopy(old);by={r['key']:r for r in rows}
def load(p):
 for _ in range(5):
  try:return json.loads(p.read_text())
  except json.JSONDecodeError:time.sleep(.2)
 raise ValueError(p)
S=load(R/'comparisons.json');jobs=load(R/'jobs.json');req={x.split('\t')[0]+'-'+x.split('\t')[2]:x.split('\t') for x in (R/'requests.tsv').read_text().splitlines()};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if (R/'receipt-path.txt').exists():D=ROOT/(R/'receipt-path.txt').read_text().strip()
else:
 D=ROOT/'kprog/results/verify-census-arm64'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');(R/'receipt-path.txt').write_text(str(D.relative_to(ROOT))+'\n')
D.mkdir(exist_ok=True,parents=True);updates=[];newlogs=[];identities={};evidence=[]
for j in jobs:
 phase=j['phase'];archive=R/(phase+'-result.tar.gz')
 if not archive.exists():continue
 out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
 with tarfile.open(archive) as t:
  for m in t.getmembers():
   assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
   p=out/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read())
 spark=load(out/(phase+'-spark-identity.json'));identity=load(R/(phase+'-identity.json'))
 assert spark['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'))
 assert spark['verified_members']==len(identity['files'])
 assert spark['verify_b_sha256']==identity['files']['kprog-raw/verify-arm64-20261202/bin/verify-b']
 assert spark['verify_guest_sha256']==identity['files']['repository/kprog/verify/verify_guest.py']
 assert spark['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
 for name,h in spark['files'].items():assert sha(out/name)==h,name
 assert len(list(out.glob('*-post-*.json')))==len(j['keys'])
 newlogs += [str(out/(k+'.log.gz')) for k in j['keys']]
 identities[phase]=dict(input=identity,spark=spark)
 evidence += [archive,R/(phase+'-identity.json')]
 for k in j['keys']:
  result=load(out/(k+'.json'));r=by[k];s=S[k];g=s['generation'];obj='kprog-raw/acensus2/acensus22/gen/'+k+'/trusted_arm64.bpf.o';assert identity['files'][obj]==s['new_B_sha256'];assert result['status'] in ('accepted','refused'),result
  r.update(previous_status=r['status'],previous_phase=r['phase'],previous_log=r['log'],previous_verify_commit=r['verify_commit'],status=result['status'],source_commit=g['source_commit'],source_commit_end=g['source_commit_end'],source_diff=g['source_diff'],source_diff_end=g['source_diff_end'],phase=phase,verify_commit=identity['verify_commit'],verify_b_source_commit=identity['verify_b_source_commit'],verify_b_sha256=spark['verify_b_sha256'],B_sha256=s['new_B_sha256'],log=str(out/(k+'.log.gz')),generation_error='')
  updates.append(r)
with (D/'vlog-summary.tsv').open('w') as f:
 subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*newlogs],stdout=f,check=True,stdin=subprocess.DEVNULL)
summaries={f[0]:f[1:] for l in (D/'vlog-summary.tsv').read_text().splitlines() if len(f:=l.split('\t'))==6}
for r in updates:
 s=summaries[r['log']];assert s[0]==r['status'];r.update(B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='));assert r['status']=='accepted' or r['error'],r
links=collections.defaultdict(list)
for p in sorted((ROOT/'kprog/results/verify-tasks').glob('*/README.md')):
 text=p.read_text(errors='replace')
 for post in set(re.findall(r'post-[A-Za-z0-9]+',text)):links[post].append(str(p.relative_to(ROOT)))
refresh=[]
for k in B['selected']:
 r=by[k];s=S.get(k,{});state=s.get('state','pending-generation')
 if r['phase'].startswith('acensus22-'):state='loaded-'+r['status']
 refresh.append(dict(key=k,post=r['post'],app=r['app'],refresh_status=state,before_status='refused',current_status=r['status'],retained_source_commit=next(x['source_commit'] for x in old if x['key']==k),candidate_source_commit=s.get('generation',{}).get('source_commit',''),candidate_source_commit_end=s.get('generation',{}).get('source_commit_end',''),comparison=s.get('comparison',''),candidate_B_sha256=s.get('new_B_sha256',''),phase=s.get('phase',''),task_receipts=';'.join(links[r['post']]),error=s.get('generation',{}).get('error','')))
fields=list(old[0]);
for r in updates:
 for key in r:
  if key not in fields:fields.append(key)
def table(name,rs,cols=None):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=cols or list(rs[0]),delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rs)
table('verdicts.tsv',rows,fields);table('refresh.tsv',refresh);table('new-verdicts.tsv',updates,fields)
counts=[]
for app in sorted({r['app'] for r in rows}):
 rs=[r for r in rows if r['app']==app];before=[r for r in old if r['app']==app]
 counts.append(dict(app=app,with_P=len(rs),baseline_accepted=sum(r['baseline']=='accepted' for r in rs),before_accepted=sum(r['status']=='accepted' for r in before),accepted=sum(r['status']=='accepted' for r in rs),refused=sum(r['status']=='refused' for r in rs),gained=sum(r['baseline']=='refused' and r['status']=='accepted' for r in rs),lost=sum(r['baseline']=='accepted' and r['status']=='refused' for r in rs),refresh_loaded=sum(r in updates for r in rs),refresh_same=sum(r['app']==app and r['refresh_status']=='same' for r in refresh),refresh_remaining=sum(r['app']==app and not(r['refresh_status'].startswith('loaded-') or r['refresh_status']=='same') for r in refresh)))
counts.append(dict(app='total',**{k:sum(r[k] for r in counts) for k in counts[0] if k!='app'}));assert len(rows)==325 and len(by)==325 and counts[-1]['lost']==0;table('counts.tsv',counts)
trans=[dict(direction='refused-to-accepted' if r['status']=='accepted' else 'accepted-to-refused',**r,introducing_commit='') for r in rows if r['baseline']!=r['status']];table('transitions.tsv',trans,['direction',*fields,'introducing_commit'])
status=collections.Counter(r['refresh_status'] for r in refresh);summary=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),start_head=B['head'],snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),selected=len(B['selected']),refresh_status=dict(status),new_loads=len(updates),new_acceptances=sum(r['status']=='accepted' for r in updates),remaining=counts[-1]['refresh_remaining'],identities=identities)
(D/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
for p in [R/'before-vlog.tsv',R/'schedule.py',R/'generate.sh',R/'load.py',R/'server.py',R/'report.py',R/'requests.tsv',R/'comparisons.json']:
 shutil.copyfile(p,D/p.name)
with tarfile.open(D/'evidence.tar.gz','w:gz') as t:
 for p in [R/'before.json',*evidence]:t.add(p,arcname=str(p.relative_to(R)),recursive=False)
 for k,s in S.items():
  for name in ['gen.json','generation.log']:
   p=R/'gen'/k/name
   if p.exists():t.add(p,arcname='generation/'+k+'/'+name,recursive=False)
lines=['# arm64 census: refresh retained checker refusals','',f"Snapshot {summary['utc']}. Predecessor: {B['predecessor']} (812fb9e4fc). Starting master {B['head']}; receipt head {summary['snapshot_head']}.",'',f"All 325 requests with P retain a checker verdict. This snapshot has {counts[-1]['accepted']} accepted and {counts[-1]['refused']} refused. Of the 134 older refused translations selected for regeneration, {len(updates)} changed B received one stock-checker load each, {status['same']} equal B retained their previous verdict, and {summary['remaining']} refreshes remain. The accepted B from the predecessor remain retained with their original source identities.",'','| Application | Before accepted / with P | After accepted / with P | 12-02 accepted / with P |','|---|---:|---:|---:|']
for c in counts:lines.append(f"| {c['app']} | {c['before_accepted']}/{c['with_P']} | {c['accepted']}/{c['with_P']} | {c['baseline_accepted']}/{c['with_P']} |")
lines+=['',f"Against the 12-02 baseline: {counts[-1]['gained']} refused-to-accepted and {counts[-1]['lost']} accepted-to-refused. transitions.tsv lists each baseline transition. No accepted-to-refused request requires attribution or a new problem task in this snapshot.",'','Every refreshed B was compared with its retained B using the coordinator comparison utility. refresh.tsv records the comparison, candidate source interval, candidate hash, load state and existing single-problem task receipts that name that request. verdicts.tsv records each actual retained or new checker verdict with the source start/end commits, B hash, checker message/index, processed instructions, log and verification-tool identity. A pending refresh retains its earlier checker verdict and source identity. Equal B retain the earlier source and verdict; their candidate generation identity remains in refresh.tsv. New source intervals are recorded as observed rather than assigned to one master revision.','', 'before-vlog.tsv contains the first one-line view of all 134 original refusals. vlog-summary.tsv is the first view of all new checker logs. evidence.tar.gz retains predecessor identities, new input manifests, transferred-file and binary identities, stock-kernel identity, guest shutdown records, new per-program results and generation records. Each completed Spark input archive was hash-checked before loading and its result archive is tied to that exact input hash. The verification executable source commit and verification script tree commit are recorded separately for every load batch.','', 'Generation runs at most three requests concurrently on lab CPUs 8-19. Spark loads use two concurrent loads in each of two independent KVM guests. No production source or performance baseline was changed.','', 'Next: continue the retained generation/scheduler/Spark workers from /workspaces/kprog-raw/acensus2/acensus22/. Start with refresh.tsv, comparisons.json, jobs.json, generate.log and the process records in the handoff result.md. Collect each new result archive and run report.py. Each remaining refresh needs its generated B comparison, then one load only when different. Newly landed generator changes after a candidate source interval remain visible through that interval; this snapshot makes no claim that all B share the receipt HEAD.']
(D/'README.md').write_text('\n'.join(lines)+'\n');table('file-sha256.tsv',[dict(file=p.name,sha256=sha(p)) for p in sorted(D.iterdir()) if p.is_file() and p.name!='file-sha256.tsv'])
print(D);print(json.dumps({k:v for k,v in summary.items() if k!='identities'},indent=2));print((D/'counts.tsv').read_text())
