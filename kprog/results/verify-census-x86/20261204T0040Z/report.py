from pathlib import Path
from collections import Counter,defaultdict
import csv,json,datetime,subprocess,hashlib,fcntl,shutil,re,statistics
R=Path('/workspaces/kprog-raw/xcensus16');P=Path('/workspaces/kprog-raw/xcensus14');M=Path('/workspaces/repository');O=R/'receipt';O.mkdir(exist_ok=True)
lock=(R/'receipt.lock').open('w');fcntl.flock(lock,fcntl.LOCK_EX)
D='kprog/results/verify-census-x86/20261204T0040Z'
def js(p):return json.loads(Path(p).read_text())
def read(p):return list(csv.DictReader(Path(p).open(),delimiter='\t'))
def write(name,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with (O/name).open('w') as f:
  w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
base=read(M/'kprog/results/verify-census-x86/20261203T1140Z/verdicts.tsv');prior={x['post']:x for x in read(M/'kprog/results/verify-census-x86/20261203T2250Z/verdicts.tsv')}
initial={x['post']:x for x in read(M/'kprog/results/verify-census-x86/20261203T2250Z/task-accepted-ledger.tsv')}
idx=js(R/'retained-index.json');by=defaultdict(list)
for c in idx:
 if c['source_commit'] and c['verify_commit'] and Path(c['loader_json']).exists():by[c['post']].append(c)
for cs in by.values():cs.sort(key=lambda c:c['mtime'],reverse=True)
ds={d['post']:d for d in map(json.loads,(R/'refresh-decisions.jsonl').read_text().splitlines())}
cache=js(R/'digest-cache.json');tools='/workspaces/.agent-state/kprog-lanes/coordinator/tools'
def digest(p):
 if str(p) not in cache:cache[str(p)]=subprocess.check_output(['python3',tools+'/bsame.py','--digest',str(p)],stdin=subprocess.DEVNULL,text=True).split()[0]
 return cache[str(p)]
def receipt(s):
 out=[]
 for x in s.split(';'):
  if x==str(R):x=D
  elif x==str(P):x='kprog/results/verify-census-x86/20261203T2250Z'
  out.append(x)
 return ';'.join(sorted(set(out)))
rows=[];extra=[];comparisons=[];gends={};vds={};logs=set()
for b in base:
 post=b['post'];d=ds.get(post);candidates=by.get(post,[]);accepted=[c for c in candidates if c['status']=='accepted'];chosen=accepted[0] if accepted else (d['retained'] if d and d['mode']=='retained' else candidates[0] if candidates else None)
 # Always keep a request's accepted verdict with the exact accepted B provenance.
 x=dict(app=b['app'],post=post,run=b['run'],entry=b['entry'],baseline_20261202=b['20261202-baseline'],before_1140Z=b['status'],before_2250Z=prior[post]['status'],accepted_before_session=post in initial,status=b['status'],source_commit=b['loaded_source_commit'] or b['source_commit'],verify_commit=b['verify_commit'],gen_json=b['loaded_gen_json'] or b['gen_json'],loader_json=b['loader_json'],verifier_log=b['verifier_log'],task_receipt='kprog/results/verify-census-x86/20261203T1140Z',refresh_state='outside-selected-refusals',refresh_source_commit='',refresh_gen_json='',refresh_verdict='',refresh_verifier_log='',accepted_B_comparison='',accepted_B_changed_by_commit='',accepted_source_predates_different_B=False,current_master_B='not-generated-at-session-head',related_task_receipts=receipt(';'.join(c['receipt'] for c in candidates)))
 if chosen:
  c=chosen;x.update(status=c['status'],source_commit=c.get('loaded_source_commit',c['source_commit']),verify_commit=c['verify_commit'],gen_json=c.get('loaded_gen_json',c['gen_json']),loader_json=c['loader_json'],verifier_log=c['verifier_log'],task_receipt=receipt(c['receipt']),source_evidence=c.get('source_evidence',c.get('loaded_gen_json',c['gen_json'])),verify_evidence=c.get('utility_evidence',receipt(c['receipt'])))
 if d:
  gp=Path(d['current_gen_json']);g=js(gp);gends[str(gp)]=g
  x.update(refresh_source_commit=g['source_commit'],refresh_gen_json=str(gp),current_master_B='generated-at-session-head' if g['source_commit']==(R/'source-commit.txt').read_text().strip() else 'generated-at-predecessor-head')
  if d['mode']=='generation-error':
   x['refresh_state']='generation-error' if gp.is_relative_to(P/'gen') or gp.is_relative_to(R/'gen') else 'pending-generation'
   x['refresh_error']=g.get('error','')
  elif d['mode']=='needs-load':x['refresh_state']='pending-first-load'
  else:
   x.update(refresh_state='verdict-complete',refresh_verdict=d['retained']['status'],refresh_verifier_log=d['retained']['verifier_log']);logs.add(d['retained']['verifier_log'])
  if x['status']=='accepted' and d['mode']!='generation-error':
   oldobj=Path(x['gen_json']).parent/'trusted_x86.bpf.o';same=digest(oldobj)==d['canonical_sha256'];x['accepted_B_comparison']='same' if same else 'different';predates=subprocess.run(['git','-C',str(M),'merge-base','--is-ancestor',x['source_commit'],g['source_commit']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0;x['accepted_B_changed_by_commit']=g['source_commit'] if not same and predates else '';x['accepted_source_predates_different_B']=bool(not same and predates)
   comparisons.append(dict(post=post,accepted_B=str(oldobj),accepted_source_commit=x['source_commit'],generated_B=str(gp.parent/'trusted_x86.bpf.o'),generated_source_commit=g['source_commit'],comparison=x['accepted_B_comparison'],generated_verdict=x['refresh_verdict'],changed_at_or_before_commit=x['accepted_B_changed_by_commit'],accepted_source_predates_different_B=x['accepted_source_predates_different_B']))
  if d.get('latest_comparison'):x['latest_retained_comparison']=d['latest_comparison']
 if x['verifier_log']:logs.add(x['verifier_log'])
 if x['gen_json'] and Path(x['gen_json']).exists():gends[x['gen_json']]=js(x['gen_json']);x['source_diff']=gends[x['gen_json']].get('source_diff','')
 if x['loader_json']:vds[x['loader_json']]=js(x['loader_json'])
 (rows if b['status'] in ('accepted','refused') else extra).append(x)
assert len(rows)==385 and len(extra)==6
p=subprocess.run(['python3',tools+'/vlog.py',*sorted(logs)],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);(O/'vlog-summary.tsv').write_text(p.stdout)
summaries={l.split('\t')[0]:l.split('\t')[1:] for l in p.stdout.splitlines()}
for x in rows+extra:
 if x['verifier_log']:
  s=summaries[x['verifier_log']];assert s[0]==x['status'],x['post'];x.update(B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='))
 else:x.update(B='',error=next(b['error'] for b in base if b['post']==x['post']),processed='',stack='')
 if x['refresh_verifier_log']:
  s=summaries[x['refresh_verifier_log']];x.update(refresh_B=s[1],refresh_first_error=s[2],refresh_processed=s[3].removeprefix('processed='))
counts=[]
for app in sorted({x['app'] for x in rows}):
 xs=[x for x in rows if x['app']==app];counts.append(dict(application=app,total=len(xs),accepted_20261202=sum(x['baseline_20261202']=='accepted' for x in xs),accepted_1140Z=sum(x['before_1140Z']=='accepted' for x in xs),source_snapshot_2250Z=sum(x['before_2250Z']=='accepted' for x in xs),accepted_before_session=sum(x['accepted_before_session'] for x in xs),accepted=sum(x['status']=='accepted' for x in xs),refused=sum(x['status']=='refused' for x in xs),refresh_complete=sum(x['refresh_state']=='verdict-complete' for x in xs),pending_generation=sum(x['refresh_state']=='pending-generation' for x in xs),generation_errors=sum(x['refresh_state']=='generation-error' for x in xs),pending_first_load=sum(x['refresh_state']=='pending-first-load' for x in xs),accepted_B_differs=sum(x['accepted_B_comparison']=='different' for x in xs)))
counts.append(dict(application='Total',**{k:sum(c[k] for c in counts) for k in counts[0] if k!='application'}));total=counts[-1]
write('verdicts.tsv',rows);write('supplemental-requests.tsv',extra);write('counts.tsv',counts);write('accepted-B-comparisons.tsv',comparisons)
trans=[]
for x in rows:
 for label,key in [('12-02','baseline_20261202'),('1140Z','before_1140Z'),('2250Z-source-snapshot','before_2250Z')]:
  if x[key]!=x['status']:trans.append(dict(comparison=label,app=x['app'],post=x['post'],before=x[key],after=x['status'],source_commit=x['source_commit'],verify_commit=x['verify_commit'],task_receipt=x['task_receipt']))
write('transitions.tsv',trans,['comparison','app','post','before','after','source_commit','verify_commit','task_receipt'])
lines=['# Request transitions','']
for label in ('12-02','1140Z','2250Z-source-snapshot'):
 gains=[x for x in trans if x['comparison']==label and x['after']=='accepted'];losses=[x for x in trans if x['comparison']==label and x['before']=='accepted'];lines += [f'{label}: {len(gains)} gains; {len(losses)} losses.','']
 for app in sorted({x['app'] for x in gains}):lines += [app+': '+', '.join(x['post'] for x in gains if x['app']==app),'']
(O/'transitions.md').write_text('\n'.join(lines)+'\n')
groups=defaultdict(list)
for x in rows:
 if x['status']=='refused':groups[x['app'],x['error']].append(x['post'])
lines=['# First checker refusals by application','']
for (app,error),posts in sorted(groups.items()):lines += [f'## {app}; {len(posts)}','',error,'',', '.join(posts),'']
(O/'groups.md').write_text('\n'.join(lines)+'\n')
refresh_groups=defaultdict(list)
for x in rows:
 if x.get('refresh_verdict')=='refused':refresh_groups[x['app'],x['refresh_first_error']].append(x)
grouplines=['# Generated census B refusals','']
for (app,error),xs in sorted(refresh_groups.items()):
 grouplines += [f'## {app}; {len(xs)}','',error,'',', '.join(x['post']+(' (retained accepted B)' if x['status']=='accepted' else '') for x in xs),'']
(O/'refresh-groups.md').write_text(chr(10).join(grouplines)+chr(10))
reqs={l.split('\t')[2]:l for l in Path('/workspaces/kprog-raw/xcensus12/requests.tsv').read_text().splitlines()}
for name,state in [('remaining-generation.tsv','pending-generation'),('pending-loads.tsv','pending-first-load')]:
 (O/name).write_text(''.join(reqs[x['post']]+'\n' for x in rows if x['refresh_state']==state))
failures=[]
for folder in (P/'gen',R/'gen'):
 for gp in folder.glob('*/gen.json'):
  g=js(gp)
  if g.get('control'):continue
  gends[str(gp)]=g
  if g['status']=='generated':continue
  commands=[];log=gp.parent/'generation.log'
  if log.exists():
   for line in log.read_text(errors='replace').splitlines():
    try:e=json.loads(line)
    except ValueError:continue
    if e.get('returncode'):commands.append(e)
  last=commands[-1] if commands else {};failures.append(dict(post=g['post'],app=g['app'],source_commit=g['source_commit'],seconds=g['seconds'],gen_json=str(gp),generation_log=str(log),returncode=last.get('returncode',''),command=json.dumps(last.get('command',[])),stderr=last.get('stderr',''),error=g.get('error','')))
write('generation-errors.tsv',failures,['post','app','source_commit','seconds','gen_json','generation_log','returncode','command','stderr','error'])
(O/'generation.jsonl').write_text(''.join(json.dumps(dict(gen_json=p,generation=g))+'\n' for p,g in sorted(gends.items())))
(O/'loader-records.jsonl').write_text(''.join(json.dumps(dict(loader_json=p,record=g))+'\n' for p,g in sorted(vds.items())))
for pattern in ('*.py','*.sh','load-tools-*.json','vlog-*.tsv','*lookups.jsonl','*adds.jsonl','load-attempts.jsonl','migration.json','recent-origins.json','provenance-check.json','source-commit.txt','compiler.sha256','generation-start.txt','generation-end.txt','generation.rc'):
 for p in R.glob(pattern):
  if p.is_file():shutil.copyfile(p,O/p.name)
if (R/'contexts').exists():shutil.copytree(R/'contexts',O/'contexts',dirs_exist_ok=True)
stamp=datetime.datetime.now(datetime.timezone.utc);pids={}
for raw in (P,R):
 for name in ('generation-worker','generation','controller','finish'):
  pf=raw/(name+'.pid')
  if pf.exists():
   pid=int(pf.read_text());sp=Path(f'/proc/{pid}/stat');pids[raw.name+'/'+name]=dict(pid=pid,state=sp.read_text().split()[2] if sp.exists() else 'exited')
newgens=[js(p) for p in (R/'gen').glob('*/gen.json')];completed={g['post'] for g in newgens};migration=js(R/'migration.json');remaining=max(0,len(migration['deferred'])-len(newgens));durations={b['post']:js(b['gen_json']).get('seconds',0) for b in base if b['gen_json']};ratios=[g['seconds']/durations[g['post']] for g in newgens if g['status']=='generated' and durations.get(g['post'])];scale=statistics.median(ratios) if ratios else 1;estimate=sum(durations.get(d['post'],140)*scale for d in migration['deferred'] if d['post'] not in completed)/2;eta=stamp+datetime.timedelta(seconds=estimate)
background=dict(time=stamp.isoformat(),pids=pids,remaining_regenerations=remaining,estimated_generation_finish=eta.isoformat(),estimate_basis='remaining prior request durations scaled by observed median generation ratio, two workers; first loads follow',source_commit=(R/'source-commit.txt').read_text().strip(),worktree_expiry='2026-12-04T03:40:00Z',old_worktree_expiry='2026-12-04T01:41:44Z')
(O/'background.json').write_text(json.dumps(background,indent=2)+'\n')
attempts=[json.loads(l) for l in (R/'load-attempts.jsonl').read_text().splitlines()];newloadstatus=Counter()
for a in attempts:
 p=Path(a['verdict_dir'])/(a['key']+'.json');newloadstatus[js(p)['status'] if p.exists() else 'pending-record']+=1
assert len(attempts)==len({(a['post'],a['canonical_sha256']) for a in attempts})
lines=['# x86 request census','',f'Snapshot {stamp.isoformat()}. The primary table covers the 385 requests accepted or refused in 1140Z. supplemental-requests.tsv preserves the other six requests. Each accepted request keeps its accepted B, source commit, verification utility commit and task receipt. source_evidence distinguishes original gen.json identities from historical source identities recovered from committed task records. A later different B keeps its separate verdict in the refresh columns. The 2250Z source snapshot had 189 accepted; its task ledger already contained 230 accepted request ids.','', '| Application | 12-02 | 1140Z | Before session | Accepted/total | Refresh complete | Pending generation | Pending first load |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for c in counts:lines.append(f'| {c["application"]} | {c["accepted_20261202"]} | {c["accepted_1140Z"]} | {c["accepted_before_session"]} | {c["accepted"]}/{c["total"]} | {c["refresh_complete"]} | {c["pending_generation"]} | {c["pending_first_load"]} |')
lines += ['',f'First loads in this continuation: {len(attempts)}; {dict(newloadstatus)}. bsame canonical comparisons retain matching B verdicts. Shared vindex lookup precedes every batch, duplicate B/context keys have one representative, and completed loads are added to the shared index. Load records retain the actual verification utility commit and binary/kernel hashes. No production changes.','',f'accepted-B-comparisons.tsv flags {total["accepted_B_differs"]} accepted request ids whose retained accepted B differs from the generated census B, and names a later source commit where the accepted B changed when ancestry establishes that order. A different predecessor B generated before the accepted source is recorded separately. The current_master_B column states which comparisons were generated at this session head; predecessor generations retain their own source. Requests outside the refused set retain prior generation provenance.','', 'Both BCC regressions, post-12BpXc and post-hrK7nx, originated at 5703027559f9294c387e51a8d321792429d81815 and were fixed by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. The 25-request BCC generation/load batch and bisection are in kprog/results/verify-tasks/xcensus6/README.md and points.jsonl.','', 'post-JnVyYp: source 10bc606d7d8e499568df55f2004dc3906a2ffda0 reached the 7200.1-second generation timeout in 1140Z; the earlier 0600Z attempt exceeded the configured 4096-byte BPF stack limit during llc-18 packed-MIR emission. It is recorded among the six supplemental requests.','', 'transitions.md and transitions.tsv list gains/losses against 12-02 and 1140Z. groups.md groups the selected request verdicts by first refusal; refresh-groups.md also lists each generated-B refusal, including the cases with a different retained accepted B. vlog-summary.tsv records verdict, refusing B index, checker message, and processed instructions. generation-errors.tsv preserves compiler exits and exact commands. All raw logs and retained B stay at their recorded PVC paths.']
(O/'README.md').write_text('\n'.join(lines)+'\n')
pending=total['pending_generation']+total['pending_first_load'];state='Completed' if not pending else 'Continuation'
result=[f'# {state} state','',f'Snapshot {stamp.isoformat()}: {total["accepted"]}/385 accepted request ids; {total["refresh_complete"]}/202 selected refusals have a generated-B verdict; {total["generation_errors"]} recorded generation errors; {total["pending_generation"]} pending generation; {total["pending_first_load"]} pending first load. New first-load outcomes: {dict(newloadstatus)}.','',f'Process ids and expected generation finish: {json.dumps(background)}.','',f'Exact next step: inspect {R}/continue.log and background.json. The controller completes the current first loads, generates remaining requests from /var/tmp/kprog-worktrees/kprog-xcensus16 with kprog/verify/gen.py, calls {R}/load-new.py once, then report.py and commit-receipt.sh. It drops the clean worktrees after committing. Preserve the per-B attempt ledger and shared vindex. For post-6o79DM compiler exit -11, start from generation-errors.tsv, the named generation.log, kprog/verifier_shaping.py frame_allocation and kprog/x86/trusted_specializer.py. The BCC fixes and post-JnVyYp generation cause are linked in README.md.','', 'Accepted requests with a changed later B are identified in accepted-B-comparisons.tsv; the exact accepted source commit and the later generated source/verdict remain separate. For a flagged later refusal, start the next compiler task from that request refresh_gen_json, refresh_first_error, verifier log window and named source commit.']
if not pending:
 result[6]=f'Exact next step: consume this receipt in the coordinator census. All 202 selected requests now have a generated-B verdict or a recorded generation cause. For post-6o79DM compiler exit -11, start from generation-errors.tsv, its named generation.log, kprog/verifier_shaping.py frame_allocation and kprog/x86/trusted_specializer.py. For later refusals of previously accepted requests, use accepted-B-comparisons.tsv and the corresponding refresh_first_error and verifier log. See {R}/finish.log for the final receipt commit and {R}/worktree-cleanup.log for removal of the clean worktree. The BCC fixes and post-JnVyYp generation cause are linked in README.md.'
(O/'result.md').write_text('\n'.join(result)+'\n')
audit=dict(requests=len(rows),supplemental=len(extra),accepted=total['accepted'],first_load_attempts=len(attempts),first_load_status=dict(newloadstatus),refresh_complete=total['refresh_complete'],refresh_generation_errors=total['generation_errors'],pending_generation=total['pending_generation'],pending_first_load=total['pending_first_load'],changed_accepted_B=total['accepted_B_differs'])
(O/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
subprocess.run(['python3',str(R/'check-provenance.py')],stdin=subprocess.DEVNULL,check=True)
shutil.copyfile(R/'provenance-check.json',O/'provenance-check.json')
write('file-sha256.tsv',[dict(file=str(p.relative_to(O)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='file-sha256.tsv'])
print((O/'counts.tsv').read_text());print(json.dumps(audit));print(json.dumps(background))
