from pathlib import Path
from collections import Counter,defaultdict
import json,csv,subprocess,datetime,hashlib,shutil,statistics,fcntl,re
R=Path('/workspaces/kprog-raw/xcensus14');G=Path('/workspaces/kprog-raw/xcensus12');M=Path('/workspaces/repository');O=R/'receipt';O.mkdir(exist_ok=True)
receipt_lock=(R/'receipt.lock').open('w');fcntl.flock(receipt_lock,fcntl.LOCK_EX)
def js(p):return json.loads(Path(p).read_text())
def tsv(name,rows,fields=None):
 fields=fields or list(dict.fromkeys(k for r in rows for k in r))
 with (O/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
def hashfile(p):
 p=Path(p);return hashlib.sha256(p.read_bytes() if p.exists() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst'])).hexdigest()
base=js(R/'baseline.json');prior={r['post']:r for r in csv.DictReader((M/'kprog/results/verify-census-x86/20261203T2231Z/verdicts.tsv').open(),delimiter='\t')}
idx=js(R/'retained-index.json');by=defaultdict(list)
for c in idx:by[c['post']].append(c)
for cs in by.values():cs.sort(key=lambda c:c['mtime'],reverse=True)
ds={d['post']:d for d in map(json.loads,(R/'refresh-decisions.jsonl').read_text().splitlines())}
reqs={l.split('\t')[2]:l for l in (G/'requests.tsv').read_text().splitlines()};selected=set(reqs)
logs={r['verifier_log'] for r in prior.values() if r.get('verifier_log')}
for d in ds.values():
 if d['mode']=='retained':logs.add(d['retained']['verifier_log'])
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*sorted(logs)],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);(O/'vlog-summary.tsv').write_text(p.stdout);su={s[0]:s[1:] for s in (l.split('\t') for l in p.stdout.splitlines())}
rows=[];grecords={};vrecords={};ledger=[];equiv=[]
for b in base:
 post=b['post'];x=dict(prior[post]);x.update(before_2231Z=prior[post]['status'],before_1140Z=b['status'],refresh_state='outside-selected-refusals' if post not in selected else 'pending-generation',refresh_source_commit='',refresh_gen_json='',refresh_B_sha256='',refresh_error='',latest_comparison='')
 cs=by.get(post,[]);x['related_task_receipts']=';'.join(sorted({c['receipt'].replace(str(R),'kprog/results/verify-census-x86/20261203T2250Z') for c in cs}));accepted=[c for c in cs if c['status']=='accepted' and c['source_commit'] and c['verify_commit']]
 if accepted:
  c=accepted[0];ledger.append(dict(app=x['app'],post=post,status='accepted',source_commit=c['source_commit'],verify_commit=c['verify_commit'],gen_json=c['gen_json'],loader_json=c['loader_json'],verifier_log=c['verifier_log'],receipt=c['receipt'].replace(str(R),'kprog/results/verify-census-x86/20261203T2250Z')))
 d=ds.get(post)
 if post in selected and d:
  g=js(d['current_gen_json']);fresh=Path(d['current_gen_json']).is_relative_to(R/'gen');x.update(refresh_source_commit=g['source_commit'],refresh_gen_json=d['current_gen_json'],refresh_B_sha256=d.get('B_sha256',''),latest_comparison=d.get('latest_comparison',''))
  if d['mode']=='retained':
   c=d['retained'];v=js(c['loader_json']);lg=js(c.get('loaded_gen_json',c['gen_json']));s=su[c['verifier_log']];assert v['status']==s[0],post
   own=str(R) in c['receipt'].split(';');x.update(status=v['status'],mode='retained',refresh_state='indexed-B-retained' if c.get('vindex_origin') else 'changed-B-first-load' if own else 'same-B-retained',source_commit=g['source_commit'],source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),gen_json=d['current_gen_json'],B_sha256=d['B_sha256'],canonical_sha256=d['canonical_sha256'],loaded_source_commit=c.get('loaded_source_commit',c['source_commit']),loaded_source_diff=lg.get('source_diff',''),loaded_gen_json=c.get('loaded_gen_json',c['gen_json']),loaded_B_sha256=hashfile(Path(c.get('loaded_gen_json',c['gen_json'])).parent/'trusted_x86.bpf.o'),verify_commit=c['verify_commit'],loader_json=c['loader_json'],verifier_log=c['verifier_log'],rc=v['rc'],B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='),task_receipt=c['receipt'].replace(str(R),'kprog/results/verify-census-x86/20261203T2250Z'))
   equiv.append(dict(post=post,retained=c['object'],generated=str(Path(d['current_gen_json']).parent/'trusted_x86.bpf.o'),canonical_sha256=d['canonical_sha256'],comparison='same',latest_comparison=d.get('latest_comparison','')))
  elif d['mode']=='needs-load':x['refresh_state']='pending-first-load'
  else:x.update(refresh_state='generation-error' if fresh else 'pending-generation',refresh_error=g.get('error',''))
 for field in ('gen_json','loaded_gen_json','refresh_gen_json'):
  pth=x.get(field)
  if pth and Path(pth).is_file():grecords[pth]=js(pth)
 if x.get('loader_json'):vrecords[x['loader_json']]=js(x['loader_json'])
 rows.append(x)
assert len(rows)==len({r['post'] for r in rows})==391
counts=[]
for app in sorted({x['app'] for x in rows}):
 xs=[x for x in rows if x['app']==app];c=dict(application=app,requests=len(xs),baseline_accepted=sum(x['20261202-baseline']=='accepted' for x in xs),before_1140Z_accepted=sum(x['before_1140Z']=='accepted' for x in xs),before_2231Z_accepted=sum(x['before_2231Z']=='accepted' for x in xs),accepted=sum(x['status']=='accepted' for x in xs),loaded=sum(x['status'] in ('accepted','refused') for x in xs),refused=sum(x['status']=='refused' for x in xs),generation_errors=sum(x['status']=='generation-error' for x in xs),without_P=sum(x['status']=='without-P' for x in xs),refresh_selected=sum(x['post'] in selected for x in xs),refresh_completed=sum(x['refresh_state'] in ('same-B-retained','changed-B-first-load','indexed-B-retained') for x in xs),pending_generation=sum(x['refresh_state']=='pending-generation' for x in xs),refresh_generation_errors=sum(x['refresh_state']=='generation-error' for x in xs),pending_first_load=sum(x['refresh_state']=='pending-first-load' for x in xs),task_accepted=sum(l['app']==app for l in ledger));counts.append(c)
counts.append(dict(application='Total',**{k:sum(c[k] for c in counts) for k in counts[0] if k!='application'}));total=counts[-1]
tsv('verdicts.tsv',rows);tsv('counts.tsv',counts);tsv('task-accepted-ledger.tsv',ledger);tsv('equivalence.tsv',equiv)
trans=[]
for r in rows:
 for label,key in [('20261202-baseline','20261202-baseline'),('20261203T1140Z','before_1140Z'),('20261203T2231Z','before_2231Z')]:
  if r[key]!=r['status']:trans.append(dict(comparison=label,app=r['app'],post=r['post'],before=r[key],after=r['status'],source_commit=r['source_commit'],loaded_source_commit=r['loaded_source_commit'],task_receipt=r['task_receipt']))
tsv('transitions.tsv',trans)
lines=['# Source-specific transitions','']
for label in ('20261202-baseline','20261203T1140Z','20261203T2231Z'):
 gains=[t for t in trans if t['comparison']==label and t['after']=='accepted' and t['before']!='accepted'];losses=[t for t in trans if t['comparison']==label and t['before']=='accepted' and t['after']!='accepted'];lines.extend([f'{label}: all-status acceptance gains {len(gains)}, losses {len(losses)}.',''])
 for app in sorted({x['app'] for x in gains}):lines.extend([app+': '+', '.join(x['post']+' ('+x['before']+')' for x in gains if x['app']==app),''])
 for before,after in [('refused','accepted'),('accepted','refused')]:
  xs=[t for t in trans if (t['comparison'],t['before'],t['after'])==(label,before,after)];lines.extend([f'{label}: {before} to {after}: {len(xs)}.',''])
  for app in sorted({x['app'] for x in xs}):lines.extend([app+': '+', '.join(x['post'] for x in xs if x['app']==app),''])
(O/'transitions.md').write_text('\n'.join(lines)+'\n')
groups=defaultdict(list)
for x in rows:
 if x['status'] in ('refused','generation-error','load-error'):groups[x['app'],x['status'],x['error']].append(x['post'])
lines=['# First checker errors by application','']
for (app,status,error),posts in sorted(groups.items()):lines.extend([f'## {app}; {status}; {len(posts)}','',error,'',', '.join(posts),''])
(O/'groups.md').write_text('\n'.join(lines)+'\n')
# Every generation attempt remains visible, including the expired predecessor worktree.
for folder in (G/'gen',R/'gen'):
 for pth in folder.glob('*/gen.json'):grecords[str(pth)]=js(pth)
(O/'generation.jsonl').write_text(''.join(json.dumps(dict(gen_json=p,generation=g),sort_keys=True)+'\n' for p,g in sorted(grecords.items())))
(O/'loader-records.jsonl').write_text(''.join(json.dumps(dict(loader_json=p,record=g),sort_keys=True)+'\n' for p,g in sorted(vrecords.items())))
for name,states in [('remaining-generation.tsv',('pending-generation','generation-error')),('pending-loads.tsv',('pending-first-load',))]:
 (O/name).write_text(''.join(reqs[x['post']]+'\n' for x in rows if x['refresh_state'] in states))
for name in ('index.py','enrich.py','index-current.py','refresh.py','refresh-index.py','load-new.py','load-ready.py','post-generation.sh','report.py','retained-index.json','unresolved-index.json','refresh-decisions.jsonl','refresh-counts.json','generate.sh','source-commit.txt','predecessor-source-commit.txt','compiler.sha256','load-attempts.jsonl','worktree-expiry.txt','commit-receipt.sh','generation-start.txt','kernel-checker.diff','kernel-provenance.json','check-retained.py','check-retained.log','check-gate.py','check-gate.log','vindex_gate.py','vindex-retained.jsonl','vindex-lookups.jsonl','vindex-adds.jsonl','generation-end.txt','generation.rc','post-generation.rc'):
 if (R/name).is_file():shutil.copyfile(R/name,O/name)
if (R/'contexts').exists():shutil.copytree(R/'contexts',O/'contexts',dirs_exist_ok=True)
for pattern in ('load-tools-*.json','vlog-*.tsv'):
 for pth in sorted(R.glob(pattern)):shutil.copyfile(pth,O/pth.name)
newgens=[js(pth) for pth in (R/'gen').glob('*/gen.json')];pids={}
failures=[]
for pth in (R/'gen').glob('*/gen.json'):
 g=js(pth)
 if g['status']=='generated':continue
 commands=[]
 log=pth.parent/'generation.log'
 if log.exists():
  for line in log.read_text(errors='replace').splitlines():
   try:entry=json.loads(line)
   except ValueError:continue
   if entry.get('returncode'):commands.append(entry)
 last=commands[-1] if commands else {}
 failures.append(dict(post=g['post'],app=g['app'],source_commit=g['source_commit'],seconds=g['seconds'],gen_json=str(pth),generation_log=str(log),returncode=last.get('returncode',''),command=json.dumps(last.get('command',[])),stderr=last.get('stderr',''),error=g['error']))
tsv('generation-errors.tsv',failures,['post','app','source_commit','seconds','gen_json','generation_log','returncode','command','stderr','error'])

for name in ('load','generation','generation-worker','post-generation'):
 pth=R/(name+'.pid')
 if pth.is_file():
  pid=int(pth.read_text());stat=Path(f'/proc/{pid}/stat');pids[name]=dict(pid=pid,state=stat.read_text().split()[2] if stat.exists() else 'exited')
stamp=datetime.datetime.now(datetime.timezone.utc);start=R/'generation-start.txt';elapsed=(stamp-datetime.datetime.fromisoformat(start.read_text().strip().replace('Z','+00:00'))).total_seconds() if start.exists() else 0
completed={g['post'] for g in newgens};ratios=defaultdict(list);baseby={b['post']:b for b in base};requestrows=[l.split('	') for l in (R/'requests.tsv').read_text().splitlines()];durations={}
for row in requestrows:durations[row[2]]=js(baseby[row[2]]['gen_json']).get('seconds',0)
for g in newgens:
 old=durations[g['post']]
 if old and g['status']=='generated':ratios[g['app']].append(g['seconds']/old)
remaining=max(0,138-len(newgens));projected=sum(durations[row[2]]*(statistics.median(ratios[row[1]]) if ratios[row[1]] else 1) for row in requestrows if row[2] not in completed)/2
eta=stamp+datetime.timedelta(seconds=projected)
background=dict(time=stamp.isoformat(),pids=pids,completed_regenerations=len(newgens),regeneration_status=dict(Counter(g['status'] for g in newgens)),remaining_regenerations=remaining,estimated_generation_finish=eta.isoformat() if eta else 'pending duration estimate',estimate_basis='prior per-request generation durations, scaled by observed median duration ratio per application, two workers; loads follow',generation_source=(R/'source-commit.txt').read_text().strip())
processes=[l.split() for l in subprocess.check_output(['ps','-eo','pid,ppid,rss,stat,etimes,comm'],text=True).splitlines()[1:]]
worker=pids.get('generation-worker',{}).get('pid',0);active=[]
for row in processes:
 if int(row[1])!=worker:continue
 pid=int(row[0]);cmd=Path(f'/proc/{pid}/cmdline')
 try:args=cmd.read_bytes().decode(errors='replace').replace(chr(0),' ')
 except OSError:continue
 match=re.search(r'post-[A-Za-z0-9]+',args);ids={pid}
 while True:
  more={int(x[0]) for x in processes if int(x[1]) in ids}
  if more<=ids:break
  ids|=more
 active.append(dict(post=match.group(0) if match else '',pid=pid,state=row[3],elapsed_seconds=int(row[4]),rss_mib=round(sum(int(x[2]) for x in processes if int(x[0]) in ids)/1024,1),descendants=[dict(pid=int(x[0]),command=x[5],state=x[3]) for x in processes if int(x[0]) in ids]))
background.update(comparison_snapshot=datetime.datetime.fromtimestamp((R/'refresh-decisions.jsonl').stat().st_mtime,datetime.timezone.utc).isoformat(),active_requests=active,worktree_expiry=(R/'worktree-expiry.txt').read_text().strip())
(O/'background.json').write_text(json.dumps(background,indent=2)+chr(10))
newloads=[json.loads(l) for l in (R/'load-attempts.jsonl').read_text().splitlines()];loadstatus=Counter()
for rec in newloads:
 pth=Path(rec['verdict_dir'])/(rec['key']+'.json')
 loadstatus[js(pth)['status'] if pth.exists() else 'pending-record']+=1
lines=['# x86 per-program census refresh','',f'Comparison snapshot {background["comparison_snapshot"]}; process snapshot {stamp.isoformat()}. Generation source: {background["generation_source"]}. Predecessor generated B keep their own source 40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4. Each row names the generated B source, the loaded B source, the verification utility commit, and its task receipt.','', '| Application | 12-02 accepted | 1140Z accepted | 2231Z accepted | Accepted/loaded | Refresh complete/selected | Pending generation | Pending first load |','|---|---:|---:|---:|---:|---:|---:|---:|']
for c in counts:lines.append(f'| {c["application"]} | {c["baseline_accepted"]} | {c["before_1140Z_accepted"]} | {c["before_2231Z_accepted"]} | {c["accepted"]}/{c["loaded"]} | {c["refresh_completed"]}/{c["refresh_selected"]} | {c["pending_generation"]} | {c["pending_first_load"]} |')
lines.extend(['',f'New first-load attempts: {len(newloads)}; outcomes: {dict(loadstatus)}. Every candidate is compared with the newest retained B and all indexed retained B for its request using bsame.py. A matching B keeps its recorded verdict. The append-only canonical attempt ledger prevents a second load. xcensus15 adds shared vindex lookup before each batch, one representative per B/context key, add after each actual load, and retained cross-request links for duplicate keys. Retained index: {len(idx)} object/verdict pairs; source-specific accepted ledger: {len(ledger)} requests.','', 'This is a source-specific snapshot. Pending refresh rows keep their preceding verdict and its source; refresh_state and refresh_gen_json identify the new attempt separately. task-accepted-ledger.tsv records prior accepted B separately from the new refresh.','', 'Both BCC regressions, post-12BpXc and post-hrK7nx: introduced by 5703027559f9294c387e51a8d321792429d81815; fixed by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. kprog/results/verify-tasks/xcensus6/README.md and points.jsonl retain the bisection and the all-25 BCC fix batch. Their accepted 1140Z verdicts remain recorded.','', 'post-JnVyYp generation cause: the 1140Z attempt at 10bc606d7d8e499568df55f2004dc3906a2ffda0 timed out after 7200.1 seconds. The earlier 0600Z attempt exceeded the configured 4096-byte BPF compiler stack limit in llc-18 packed-MIR emission. These generation records remain in the earlier census receipts. It is outside this refresh of the 202 checker-refused requests.','', 'transitions.md lists gains and losses against 12-02, 1140Z and 2231Z. groups.md lists every first refusal by application. vlog-summary.tsv contains one-line verdict, B index and processed-instruction summaries. generation-errors.tsv records each current generation failure and its last failing compiler command. generation.jsonl preserves every generation record, including the 138 missing-source failures from the predecessor worktree. loader-records.jsonl preserves each selected loader record. load-tools records identify verification source and before/after hashes. check-retained.log records reuse of an actual indexed x86 verdict with zero loads; check-gate.log records 33 candidates reduced to 31 B/context representatives. kernel-provenance.json records the retained image hash and source-checkout limits; kernel-checker.diff records the source diff against c23719abc330. Production changes: zero.'])
(O/'README.md').write_text('\n'.join(lines)+'\n')
result=f'''# Continuation state

Snapshot {stamp.isoformat()}: {total['refresh_completed']}/202 refreshes completed; {total['pending_generation']} pending generation; {total['pending_first_load']} generated B pending first load. Regeneration in this task: {len(newgens)}/138 completed. New first-load outcomes: {dict(loadstatus)}.

Background processes and generation estimate are in background.json: {json.dumps(background)}.

Exact next step: inspect generation-errors.tsv and the post-6o79DM generation.log for the pre-prologue MIR compiler exit -11; its source entry is kprog/verifier_shaping.py frame_allocation via kprog/x86/trusted_specializer.py. For census completion, keep the existing generation dispatcher in /var/tmp/kprog-worktrees/kprog-xcensus14 and its raw outputs. The post-generation controller waits for its exit, then refreshes all tracked receipt references, compares canonical B identities, and loads only distinct B without an existing canonical attempt. Use python3 {R}/refresh-index.py < /dev/null to refresh comparisons. When generation and post-generation have exited, run python3 {R}/report.py < /dev/null and refresh the committed receipt. load-new.py refuses to compete with the active generation worker. Do not launch a second generator or duplicate the existing load batch. Read vlog summaries before refusal windows.

Worktree was created around 2026-12-03T22:42Z; its 3-hour TTL ends around 2026-12-04T01:42Z. If the generation estimate reaches the TTL, preserve each running request and schedule the unfinished requests in a fresh task worktree; the remaining-generation.tsv in this snapshot is not a live dispatcher queue. Every gen.json and raw log stays on /workspaces. No production changes were made. The BCC regressions and post-JnVyYp generation cause are resolved in the retained records described in README.md.
'''
if total['pending_generation']==0 and total['pending_first_load']==0:
 result=chr(10).join(['# Completed refresh','',f'Snapshot {stamp.isoformat()}: {total['refresh_completed']} selected refusals have a newly generated B comparison and verdict; {total['refresh_generation_errors']} have recorded generation errors in generation-errors.tsv. New first-load outcomes: {dict(loadstatus)}. Source commits and utility identities are in verdicts.tsv. Full application counts are in counts.tsv; transition lists and first errors are in transitions.md and groups.md.','',f'Exact next step: consume this receipt in the coordinator census. For recorded compiler failures, start from generation-errors.tsv, its named generation.log, kprog/verifier_shaping.py frame_allocation and kprog/x86/trusted_specializer.py. The post-generation controller commits this receipt with commit-receipt.sh, then drops the clean xcensus14 worktree. Check completion-commit.log and worktree-cleanup.log under {R}. No production change. The BCC fix and post-JnVyYp generation cause remain linked in README.md.',''])
else:
 result += chr(10)+f'The post-generation controller commits its final receipt after a successful report and drops the clean worktree after the push. Check {R}/completion-commit.log and worktree-cleanup.log.'+chr(10)
(O/'result.md').write_text(result)
for x in rows:
 assert x['source_commit'] or x['status']=='without-P',x['post']
 if x['status'] in ('accepted','refused','load-error'):
  assert x['verify_commit'] and x['loaded_source_commit'],x['post'];assert js(x['loader_json'])['status']==x['status'],x['post']
assert len(newloads)==len({(d['post'],d['canonical_sha256']) for d in newloads})
audit=dict(requests=len(rows),completed_comparisons=len(equiv),new_first_loads=len(newloads),new_load_status=dict(loadstatus),accepted_to_refused_1140Z=sum(x['before_1140Z']=='accepted' and x['status']=='refused' for x in rows),refresh_complete=total['refresh_completed']==202)
(O/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
tsv('file-sha256.tsv',[dict(file=pth.name,sha256=hashfile(pth)) for pth in sorted(O.iterdir()) if pth.is_file() and pth.name!='file-sha256.tsv'])
print((O/'counts.tsv').read_text());print(json.dumps(background));print(json.dumps(audit))
