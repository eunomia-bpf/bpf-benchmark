from pathlib import Path
import json,csv,subprocess,collections,datetime,hashlib,copy,tarfile
R=Path('/workspaces/kprog-raw/acensus24');ROOT=Path('/workspaces/repository');B=json.loads((R/'before.json').read_text());records=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};pinned=(R/'source-commit.txt').read_text().strip();D=ROOT/(R/'receipt-path.txt').read_text().strip();D.mkdir(parents=True,exist_ok=True);now=datetime.datetime.now(datetime.timezone.utc).isoformat();rows=copy.deepcopy(B['rows']);by={r['key']:r for r in rows};imports=[];holds=[];logs=[]
mapping={
 'post-DVhNxO':('612f2d54ccddbcbb624f9fc908e25454bd4a758e','arange17'),
 'post-bVURI0':('0a8a2de82dd8a611dbafece6fdddde0a53c17592','aframe36'),
 'post-RMTm3H':('0a8a2de82dd8a611dbafece6fdddde0a53c17592','aframe36'),
 'post-1P8iCQ':('376ecacb7a7ad378473eb194c0b082830bf8f3d1','aptr8'),
 'post-3EoiYE':('376ecacb7a7ad378473eb194c0b082830bf8f3d1','aptr8'),
 'post-VOLYpk':('376ecacb7a7ad378473eb194c0b082830bf8f3d1','aptr8'),
 'post-3rjXmg':('d5ac98942b67eedc8b61b4873b95e777874d35fa','aptr10'),
 'post-bTxmEa':('d5ac98942b67eedc8b61b4873b95e777874d35fa','aptr10'),
 'post-3Uazo3':('b45e7a3e93','copyhelper/round6'),
 'post-7M3lwH':('d3303002238d3efb8dd036de75bb94ad12a8f068','copyhelper/round15'),
 'post-Zu6W0y':('d3303002238d3efb8dd036de75bb94ad12a8f068','copyhelper/round15')}
def ancestor(c):return bool(c) and subprocess.run(['git','merge-base','--is-ancestor',c,'master'],cwd=ROOT,capture_output=True).returncode==0
def generation(obj):
 p=Path(obj).parent/'gen.json';return json.loads(p.read_text()) if p.exists() else {}
for k,x in B['imports'].items():
 r=by[k];g=generation(x['object']);source=g.get('source_commit','');landed=source if ancestor(source) else '';receipt=''
 if not landed and r['post'] in mapping:
  landed,task=mapping[r['post']];assert ancestor(landed);receipt='kprog/results/verify-tasks/'+task+'/README.md'
 if not landed:
  holds.append(dict(request=k,post=r['post'],verdict='accepted',source_commit=source,B=x['object'],log=x['log'],task=x['task'],reason='retained candidate acceptance; landing association pending'));r['candidate_acceptance']=x['log'];r['refresh_state']='retained-candidate-no-regeneration';continue
 r.update(status='accepted',previous_status=r['status'],previous_log=r['log'],log=x['log'],source_commit=source,source_commit_end=g.get('source_commit_end',''),retained_B=x['object'],landed_commit=landed,task_receipt=receipt,phase='retained-task-acceptance',verdict_reuse='retained acceptance; zero regeneration and zero reload',B_sha256=(hashlib.sha256(Path(x['object']).read_bytes()).hexdigest() if Path(x['object']).exists() else ''),B_digest=x['B_digest'],verify_b_sha256=json.loads(x['context']).get('verify_b_sha256',''),generation_error='',error='');logs.append(x['log']);imports.append(dict(request=k,post=r['post'],source_commit=source,landed_commit=landed,receipt=receipt,index=x))
merged_before=copy.deepcopy(rows)
for k,x in records.items():
 r=by[k];r['refresh_state']=x['status'];r['candidate_source_commit']=x['source_commit'];r['candidate_generation']=x['generation'];r['comparison']=x.get('comparison','');r['candidate_B']=x.get('B','')
 if x['status'] not in ('accepted','refused'):continue
 r.update(previous_status=r['status'],previous_log=r['log'],status=x['status'],log=x['log'],source_commit=x['source_commit'],source_commit_end=x['source_commit'],source_diff='',source_diff_end='',retained_B=x['B'],B_sha256=x['B_sha256'],verify_commit=x['verify_commit'],verify_b_sha256=x['verify_b_sha256'],phase=x.get('batch',x['mode']),verdict_reuse=x['mode'],generation_error='',error='');logs.append(x['log'])
# Summaries are retained without printing checker output.
if logs:
 with (D/'vlog-summary.tsv').open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*dict.fromkeys(logs)],stdin=subprocess.DEVNULL,stdout=f,check=True)
 summaries={l.split('\t')[0]:l.split('\t')[1:] for l in (D/'vlog-summary.tsv').read_text().splitlines() if len(l.split('\t'))==6}
 for r in rows:
  s=summaries.get(r['log'])
  if s:
   r.update(B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='))
for r in rows:
 if r['key'] in B['selected'] and r['key'] not in records:r['refresh_state']='pending-generation'
def table(name,rs,fields=None):
 fields=fields or list(dict.fromkeys(k for x in rs for k in x))
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rs)
table('verdicts.tsv',rows);table('refresh.tsv',[dict(request=k,post=by[k]['post'],app=by[k]['app'],state=records.get(k,{}).get('status','pending-generation'),**{n:records.get(k,{}).get(n,'') for n in ['source_commit','B','comparison','log','mode','context','previous_B','batch','error']}) for k in B['selected']]);table('retained-candidate-acceptances.tsv',holds,['request','post','verdict','source_commit','B','log','task','reason'])
counts=[]
for app in sorted({r['app'] for r in rows}):
 rs=[r for r in rows if r['app']==app];old=[r for r in B['rows'] if r['app']==app];mb=[r for r in merged_before if r['app']==app]
 counts.append(dict(app=app,with_P=len(rs),previous_census_accepted=sum(r['status']=='accepted' for r in old),merged_before_accepted=sum(r['status']=='accepted' for r in mb),accepted=sum(r['status']=='accepted' for r in rs),refused=sum(r['status']=='refused' for r in rs),selected=sum(r['key'] in B['selected'] for r in rs),generated=sum(r['key'] in records for r in rs),first_loads=sum(records.get(r['key'],{}).get('mode')=='one-changed-B-load' for r in rs),reused=sum(records.get(r['key'],{}).get('mode')=='retained-index' for r in rs),pending=sum(r['key'] in B['selected'] and records.get(r['key'],{}).get('status') not in ('accepted','refused') for r in rs),generation_errors=sum(records.get(r['key'],{}).get('status')=='generation-error' for r in rs)))
counts.append(dict(app='total',**{k:sum(r[k] for r in counts) for k in counts[0] if k!='app'}));table('counts.tsv',counts)
trans=[dict(request=r['key'],post=r['post'],app=r['app'],before=next(x['status'] for x in B['rows'] if x['key']==r['key']),after=r['status'],source_commit=r['source_commit'],log=r['log'],mode=r['verdict_reuse']) for r in rows if r['status']!=next(x['status'] for x in B['rows'] if x['key']==r['key'])];table('transitions.tsv',trans,['request','post','app','before','after','source_commit','log','mode'])
groups=collections.Counter((r['app'],r.get('error') or r.get('generation_error') or 'see retained log') for r in rows if r['status']=='refused');table('first-refusal-groups.tsv',[dict(app=a,first_refusal=e,count=n) for (a,e),n in sorted(groups.items())])
pids={n:(R/(n+'.pid')).read_text().strip() for n in ['generate','driver','server']};g=[json.loads(p.read_text()) for p in (R/'gen').glob('*/gen.json')];total=counts[-1]
assert all(x['source_commit']==pinned and x.get('source_commit_end',pinned)==pinned and not x.get('source_diff') and not x.get('source_diff_end') for x in g)
audit=dict(utc=now,pinned_source=pinned,current_master=subprocess.check_output(['git','rev-parse','master'],cwd=ROOT,text=True).strip(),verify_commit=(R/'verify-commit.txt').read_text().strip(),counts=counts,imports=imports,retained_candidate_acceptances=holds,generation_status=dict(collections.Counter(x['status'] for x in g)),record_status=dict(collections.Counter(x['status'] for x in records.values())),pids=pids,background_complete=(R/'driver.done').exists());(D/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
for name in ['setup.py','generate.sh','driver.py','server.py','load.py','report.py','process-state.txt','source-audit.json','source-commit.txt','verify-commit.txt','jobs.json','records.json']:
 p=R/name
 if p.exists():(D/name).write_bytes(p.read_bytes())
with tarfile.open(D/'evidence.tar.gz','w:gz') as t:
 for n in ['before.json','generate.log','driver.log','generate.rc']:
  if (R/n).exists():t.add(R/n,arcname=n,recursive=False)
 for p in (R/'gen').glob('*/gen.json'):t.add(p,arcname=str(p.relative_to(R)),recursive=False)
 for p in R.glob('acensus24-*-identity.json'):t.add(p,arcname=p.name,recursive=False)
 for p in (R/'results').glob('*/*') if (R/'results').exists() else []:t.add(p,arcname=str(p.relative_to(R)),recursive=False)
lines=['# arm64 census refresh','',f'Snapshot {now}. Generation is pinned to {pinned}; verification utility source {(R/"verify-commit.txt").read_text().strip()}.', '',f"The previous census accepted 200/325. Landed task receipts supply {len(imports)} additional retained acceptances. This refresh currently counts {total['accepted']}/325 accepted and {total['refused']} refused. {len(B['retained_acceptances'])} requests with a retained acceptance received zero generation and zero reload in this task; {len(holds)} candidate acceptance awaits landing association and remains recorded separately.",'','| Application | Previous census | Merged before refresh | Current |','|---|---:|---:|---:|']
for c in counts:lines.append(f"| {c['app']} | {c['previous_census_accepted']}/{c['with_P']} | {c['merged_before_accepted']}/{c['with_P']} | {c['accepted']}/{c['with_P']} |")
lines+=['',f"Selected requests: {total['selected']}. Completed generation: {len(g)}; first loads: {total['first_loads']}; indexed verdict reuses: {total['reused']}; generation errors: {total['generation_errors']}; pending: {total['pending']}.",'','verdicts.tsv records retained and refreshed verdicts with their source and log. refresh.tsv records the pinned candidate and bsame comparison separately. transitions.tsv distinguishes imported task acceptances from refresh results. first-refusal-groups.tsv groups the current refusals. Original recorded verdicts remain in the predecessor receipt and index. audit.json binds rebased acceptance sources to their landing receipts. evidence.tar.gz retains generation identities, input hashes, Spark identities, checker logs and driver logs. The loader JSON supplies verdicts; vlog-summary.tsv supplies the first refusal, B index and processing count.','', 'Background jobs and exact continuation are in result.md. No production or timing source changed.'];(D/'README.md').write_text('\n'.join(lines)+'\n')
result=['# acensus24 continuation','',f'Snapshot {now}. Receipt: {D.relative_to(ROOT)}. Pinned source {pinned}.','',f"Accepted {total['previous_census_accepted']} -> {total['accepted']}/325 relative to the previous census; merged retained baseline {total['merged_before_accepted']}/325. {total['first_loads']} first changed-B loads and {total['reused']} indexed verdict reuses. {total['pending']} selected requests remain pending and {total['generation_errors']} have generation errors. Production commits: none. Receipt checkpoint 25a2ee604652974f055155a2b6b2964071b5ef37 is pushed.",'', 'Exact next step: preserve the existing generator, driver and Spark workers. Read /workspaces/kprog-raw/acensus24/{records.json,jobs.json,driver.log,generate.log} and the receipt refresh.tsv. The driver compares each completed B to the latest indexed B with bsame.py, claims it before its first load, then checks archive and per-file hashes and adds its observed verdict to the shared index. Let these same processes finish; do not launch another generation or load for an outstanding key. Run python3 /workspaces/kprog-raw/acensus24/report.py < /dev/null to reconcile and update this receipt. Commit explicit receipt files with csub/commit.sh. After generate.rc and driver.done exist and all jobs are collected, drop acensus24 through wt.sh and stop only this task\'s server.','',f"Workspace PIDs: generator shell {pids['generate']}; driver {pids['driver']}; transfer server {pids['server']} on 19274. Generator supervisor is recorded in process-state.txt. Spark1 worker 1325968 and Spark2 worker 1173092 are in /home/yunwei37/kprog-verify/acensus24/; their guest.pid and worker.log name active guests. These are this task's processes.",'', 'Estimated remaining run window: 2026-12-04 11:00?12:00 UTC, based on four concurrent generation jobs and the current heavy first requests; generation.rc and driver.done are the completion signals. The worktree was created around 09:11 UTC and its three-hour TTL ends around 12:11 UTC. Continue before 11:30 UTC to close it within TTL. The worktree must remain while generation reads its pinned source.','', 'Blockers: background generation and first loads remain active. The retained candidate post-DVhNxO acceptance needs its production landing association; its accepted verdict is preserved and it is neither regenerated nor reloaded here. Start from /workspaces/kprog-raw/arange14/gen17/ and its indexed log, then check the arange17 receipt or landing when available.','', 'No checker, kernel, P or timing input was edited. Per-application counts are in counts.tsv.']
(D/'result.md').write_text('\n'.join(result)+'\n');(Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/acensus24')/'result.md').write_text((D/'result.md').read_text())
print('receipt',str(D.relative_to(ROOT)),'accepted',total['accepted'],'first-loads',total['first_loads'],'pending',total['pending'],'generation-errors',total['generation_errors'])
