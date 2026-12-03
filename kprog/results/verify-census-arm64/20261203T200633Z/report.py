from pathlib import Path
import json,csv,hashlib,tarfile,subprocess,datetime,collections,shutil,copy,re
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/acensus2/acensus23');P=R.parent/'acensus22';C=json.loads((R/'catalog.json').read_text());old=C['before'];rows=copy.deepcopy(old);by={r['key']:r for r in rows};S=json.loads((R/'comparisons.json').read_text());jobs=json.loads((R/'jobs.json').read_text());known=json.loads((R/'known.json').read_text());selected=json.loads((P/'before.json').read_text())['selected'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
if (R/'receipt-path.txt').exists():D=ROOT/(R/'receipt-path.txt').read_text().strip()
else:D=ROOT/'kprog/results/verify-census-arm64'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ');(R/'receipt-path.txt').write_text(str(D.relative_to(ROOT))+'\n')
D.mkdir(parents=True,exist_ok=True);logs=[];imports=[];loaded=[];identities={};raw_evidence=[]
for k,s in S.items():
 if s['state'] not in ['same','same-cross-request']:continue
 r=by[k];v=dict(s['retained']);g=s['generation'] if s['state']=='same-cross-request' else v['generation'];v['B_sha256']=s['new_B_sha256'] if s['state']=='same-cross-request' else v['B_sha256'];logs.append(v['log'])
 if r['B_sha256']!=v['B_sha256'] or r['status']!=v['status']:
  imports.append(k);r.update(previous_status=r['status'],previous_phase=r['phase'],previous_log=r['log'],previous_verify_commit=r['verify_commit'],status=v['status'],B_sha256=v['B_sha256'],source_commit=g['source_commit'],source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),phase='reused-task-verdict',verify_commit='',verify_b_source_commit='',verify_b_sha256='',log=v['log'],generation_error='')
 r['verdict_origin_request']=s.get('cross_request',k);r['retained_B']=str(R/'gen'/k/'trusted_arm64.bpf.o') if s['state']=='same-cross-request' else v['obj'];r['task_receipt']=v['origin'];r['verdict_reuse']='same verifier-relevant B'
for j in jobs:
 phase=j['phase'];a=R/(phase+'-result.tar.gz')
 if not a.exists():continue
 out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
 with tarfile.open(a) as t:
  for m in t:
   assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
   p=out/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read())
 spark=read(out/(phase+'-spark-identity.json'));ident=read(R/(phase+'-identity.json'));assert spark['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'));assert spark['verified_members']==len(ident['files']);assert spark['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265';assert spark['verify_b_sha256']==ident['files']['kprog-raw/verify-arm64-20261202/bin/verify-b'];assert spark['verify_guest_sha256']==ident['files']['repository/kprog/verify/verify_guest.py']
 for name,h in spark['files'].items():assert sha(out/name)==h
 assert len(list(out.glob('*-post-*.json')))==len(j['keys']);identities[phase]=dict(input=ident,spark=spark);raw_evidence += [a,R/(phase+'-identity.json')]
 for k in j['keys']:
  s=S[k];g=s['generation'];prior=json.loads((P/'before.json').read_text())['identities'][k];assert any(v==prior['native_sha256'] for n,v in ident['files'].items() if n.endswith('/request.native.o')),k;v=read(out/(k+'.json'));assert v['status'] in ['accepted','refused'],v;assert ident['files']['kprog-raw/acensus2/acensus23/gen/'+k+'/trusted_arm64.bpf.o']==s['new_B_sha256'];log=str(out/(k+'.log.gz'));logs.append(log);r=by[k];loaded.append(k)
  r.update(previous_status=r['status'],previous_phase=r['phase'],previous_log=r['log'],previous_verify_commit=r['verify_commit'],status=v['status'],B_sha256=s['new_B_sha256'],source_commit=g['source_commit'],source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),source_diff_end=g.get('source_diff_end',''),phase=phase,verify_commit=ident['verify_commit'],verify_b_source_commit=ident['verify_b_source_commit'],verify_b_sha256=spark['verify_b_sha256'],log=log,generation_error='',retained_B=str(R/'gen'/k/'trusted_arm64.bpf.o'),task_receipt='',verdict_reuse='one changed-B load')
with (D/'vlog-summary.tsv').open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*dict.fromkeys(logs)],stdin=subprocess.DEVNULL,stdout=f,check=True)
sums={v[0]:v[1:] for line in (D/'vlog-summary.tsv').read_text().splitlines() if len(v:=line.split('\t'))==6}
for r in rows:
 if r['log'] in sums:
  s=sums[r['log']];assert s[0]==r['status'];r.update(B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='))
links=collections.defaultdict(list)
for task,t in C['receipts'].items():
 for post in t['posts']:links[post].append(str(Path(t['path']).relative_to(ROOT)))
refresh=[]
for k in selected:
 s=S.get(k,{});r=by[k];state='loaded-'+r['status'] if k in loaded else s.get('state','pending-generation')
 refresh.append(dict(key=k,post=r['post'],app=r['app'],refresh_status=state,before_status=next(x['status'] for x in old if x['key']==k),current_status=r['status'],candidate_source_commit=s.get('generation',{}).get('source_commit',''),candidate_source_commit_end=s.get('generation',{}).get('source_commit_end',''),candidate_B_sha256=s.get('new_B_sha256',''),retained_B=s.get('retained',{}).get('obj',''),retained_origin=s.get('retained',{}).get('origin',''),comparison=s.get('comparison',''),task_receipts=';'.join(links[r['post']]),generation_error=s.get('generation',{}).get('error_head','')))
cols=list(dict.fromkeys(k for r in rows for k in r))
def table(n,rs,fields=None):
 with (D/n).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rs[0]),delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rs)
table('verdicts.tsv',rows,cols);table('refresh.tsv',refresh);table('new-verdicts.tsv',[by[k] for k in loaded],cols)
counts=[]
for app in sorted({r['app'] for r in rows}):
 rs=[r for r in rows if r['app']==app];bs=[r for r in old if r['app']==app]
 counts.append(dict(app=app,with_P=len(rs),baseline_accepted=sum(r['baseline']=='accepted' for r in rs),before_accepted=sum(r['status']=='accepted' for r in bs),accepted=sum(r['status']=='accepted' for r in rs),refused=sum(r['status']=='refused' for r in rs),gained=sum(r['baseline']=='refused' and r['status']=='accepted' for r in rs),lost=sum(r['baseline']=='accepted' and r['status']=='refused' for r in rs),new_loads=sum(r['key'] in loaded for r in rs),same=sum(r['app']==app and r['refresh_status'].startswith('same') for r in refresh),remaining=sum(r['app']==app and not(r['refresh_status'].startswith('same') or r['refresh_status'].startswith('loaded-')) for r in refresh)))
counts.append(dict(app='total',**{k:sum(r[k] for r in counts) for k in counts[0] if k!='app'}));assert len(rows)==325 and len(by)==325;table('counts.tsv',counts)
trans=[dict(direction='refused-to-accepted' if r['status']=='accepted' else 'accepted-to-refused',**r,introducing_commit='') for r in rows if r['baseline']!=r['status']];table('transitions.tsv',trans,['direction',*cols,'introducing_commit'])
summary=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),snapshot_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),selected=len(selected),refresh_status=dict(collections.Counter(r['refresh_status'] for r in refresh)),new_loads=len(loaded),imports=imports,remaining=counts[-1]['remaining'],identities=identities);(D/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
for name in ['audit.py','associate_late.py','associate_manifests.py','generation-errors.tar.gz','retry.py','cross-load-audit.json','catalog.py','cross.py','cross_index.py','associate.py','known.py','compare.py','package.py','report.py','continue.sh','load.py','server.py','comparisons.json','known-issues.json','latest-vlog.tsv']:
 shutil.copyfile(R/name,D/name)
with tarfile.open(D/'evidence.tar.gz','w:gz') as t:
 for p in [R/'known.json',R/'cross-index.json',R/'before.json',*raw_evidence]:t.add(p,arcname=str(p.relative_to(R)),recursive=False)
 for k,s in S.items():
  p=P/'gen'/k/'gen.json'
  if p.exists():t.add(p,arcname='generation/'+k+'/gen.json',recursive=False)
lines=['# arm64 census refresh with retained task verdicts','',f"Snapshot {summary['utc']}; master {summary['snapshot_head']}. Predecessor: kprog/results/verify-census-arm64/20261203T193154Z/. Each request keeps its B source commit and source interval.",'',f"All 325 requests with P have a retained verdict: {counts[-1]['accepted']} accepted, {counts[-1]['refused']} refused. This session selected 134 older refusals for refresh; {counts[-1]['same']} identical B reuse their recorded verdict, {len(loaded)} different B received one load each, and {summary['remaining']} refreshes remain.",'','| Application | Before | After | 12-02 baseline |','|---|---:|---:|---:|']
for c in counts:lines.append(f"| {c['app']} | {c['before_accepted']}/{c['with_P']} | {c['accepted']}/{c['with_P']} | {c['baseline_accepted']}/{c['with_P']} |")
lines+=['',f"Against the baseline: {counts[-1]['gained']} refused-to-accepted and {counts[-1]['lost']} accepted-to-refused transitions. transitions.tsv names every request. Every accepted-to-refused request needs an introducing-commit attribution and a separate problem task.",'', 'Before a new load, comparisons cover the census B, associated task-result B, and other discovered task generations for that request. An identical B keeps its recorded verdict. A match to a generation without an associated result is held for association. refresh.tsv links task receipts. known.json in evidence.tar.gz retains each comparison input B path, generation identity, verdict log and origin. Extracted original inputs remain under raw acensus23/retained-artifacts/.','', 'verdicts.tsv records each actual verdict and B source commit; refresh.tsv records candidate source intervals separately. Reused task verdicts link their original task receipt for verification-tool identity. Own batches record the verification tree, script last-change commit, verify-b source commit and executable hash in audit.json. Input archive and transferred-file hashes are checked on the Spark. Result hashes, kernel image and guest shutdown records are checked before writing this receipt. vlog-summary.tsv is the first view of newly consumed checker logs.','', 'Generation continues from raw acensus22/ using its existing three-worker process. continue.sh compares completed records and dispatches only changed B. Spark workers use independent directories and two concurrent loads per guest. No production source or timing result changed.','', 'Next: continue generation, comparison and load processes. Start with refresh.tsv, comparisons.json, known-issues.json, continue.log and coordinator/cx/acensus23/result.md. Diagnose saved generation errors and associate held task B before dispatch. Pending refreshes retain their earlier verdicts. This mixed-source census explicitly records each B source and does not assert a common source HEAD.']
lines += ['', 'The cross-request audit found one repeated B load in the initial batch: post-5sOQk2 matches retained post-BvRFVA in both canonical B and loader context. The pre-load comparison covered its own request and missed the other request. Both results remain recorded. Subsequent dispatch uses the full 325-request canonical and loader-context index; cross-load-audit.json retains the repeated-load evidence.']
(D/'README.md').write_text('\n'.join(lines)+'\n');table('file-sha256.tsv',[dict(file=p.name,sha256=sha(p)) for p in sorted(D.iterdir()) if p.is_file() and p.name!='file-sha256.tsv'])
print(D);print((D/'counts.tsv').read_text());print('new logs');print('\n'.join(line for line in (D/'vlog-summary.tsv').read_text().splitlines() if '/acensus23/results/' in line))
