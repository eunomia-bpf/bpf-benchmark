from pathlib import Path
from collections import Counter,defaultdict
import json,csv,subprocess,datetime,hashlib,shutil
R=Path('/workspaces/kprog-raw/xcensus13');G=Path('/workspaces/kprog-raw/xcensus12');M=Path('/workspaces/repository');O=R/'receipt';O.mkdir(exist_ok=True)
base=json.loads((R/'baseline.json').read_text());index=json.loads((R/'retained-index.json').read_text());ds={d['post']:d for d in map(json.loads,(R/'decisions.jsonl').read_text().splitlines())};selected={l.split('\t')[2] for l in (G/'requests.tsv').read_text().splitlines()};by={}
for c in index:by.setdefault(c['post'],[]).append(c)
logs={b['verifier_log'] for b in base if b['verifier_log']}
baseby={b['post']:b for b in base}
for c in index:
 if c['post'] not in selected and c['status']=='accepted' and baseby[c['post']]['status']!='accepted':logs.add(c['verifier_log'])
for d in ds.values():
 if d['mode']=='retained':logs.add(d['retained']['verifier_log'])
# Summarize the checker logs before reading any diagnostic window.
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*sorted(logs)],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);(O/'vlog-summary.tsv').write_text(p.stdout);summaries={x[0]:x[1:] for x in (l.split('\t') for l in p.stdout.splitlines())}
def tsv(name,rows,fields=None):
 with (O/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
def js(p):return json.loads(Path(p).read_text())
def fullhash(p):
 p=Path(p);data=p.read_bytes() if p.is_file() else subprocess.check_output(['zstd','-dcq',str(p)+'.zst']);return hashlib.sha256(data).hexdigest()
rows=[];genrecords={};loadrecords={};known=[]
for b in base:
 x=dict(b);post=x['post'];x.update(before_1140Z=b['status'],before_source_commit=b['source_commit'],refresh_state='outside-selected-refusals',refresh_source_commit='',refresh_gen_json='',refresh_B_sha256='',latest_comparison='',task_receipt='kprog/results/verify-census-x86/20261203T1140Z',related_task_receipts=';'.join(sorted({c['receipt'] for c in by.get(post,[]) if '1140Z' not in c['receipt']})))
 accepted=[c for c in reversed(by.get(post,[])) if c['status']=='accepted']
 if accepted:
  c=next((c for c in accepted if c['source_commit'] and c['verify_commit']),accepted[0]);known.append(dict(app=b['app'],post=post,status=c['status'],source_commit=c['source_commit'],source_diff=js(c['gen_json']).get('source_diff',''),source_evidence=c.get('source_evidence',c['gen_json']),verify_commit=c['verify_commit'],gen_json=c['gen_json'],loader_json=c['loader_json'],verifier_log=c['verifier_log'],receipt=c['receipt'],current_refresh='pending' if post in selected else 'not-selected'))
 if post not in selected and b['status']!='accepted' and accepted:
  c=next((c for c in accepted if c['source_commit'] and c['verify_commit']),accepted[0]);g=js(c['gen_json']);v=js(c['loader_json']);su=summaries[c['verifier_log']];sha=fullhash(c['object'])
  assert c['source_commit']==(G/'source-commit.txt').read_text().strip() and not g.get('source_diff'),post
  x.update(status=v['status'],mode='retained-task',refresh_state='task-accepted-outside-selected-refusals',source_commit=c['source_commit'],source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),gen_json=c['gen_json'],B_sha256=sha,loaded_source_commit=c['source_commit'],loaded_source_diff=g.get('source_diff',''),loaded_gen_json=c['gen_json'],loaded_B_sha256=sha,verify_commit=c['verify_commit'],loader_json=c['loader_json'],verifier_log=c['verifier_log'],rc=v['rc'],B=su[1],error=su[2],processed=su[3].removeprefix('processed='),stack=su[4].removeprefix('stack='),task_receipt=c['receipt'])
  for z in known:
   if z['post']==post:z['current_refresh']='retained-task-accepted'
 if post in selected:
  x['refresh_state']='pending-generation';d=ds.get(post)
  if d:
   gj=Path(d['current_gen_json']);g=js(gj);genrecords[str(gj)]=g;x.update(refresh_source_commit=g['source_commit'],refresh_gen_json=str(gj),refresh_B_sha256=d.get('B_sha256',''),latest_comparison=d.get('latest_comparison',''))
   assert g.get('source_commit')==(G/'source-commit.txt').read_text().strip() or g['status']!='generated',post
   if d['mode']=='retained':
    c=d['retained'];loaded=js(c['gen_json']);v=js(c['loader_json']);s=summaries[c['verifier_log']];assert v['status']==s[0] and loaded['post']==post,post
    x.update(status=v['status'],mode='retained',refresh_state=('changed-B-first-load' if c['receipt']==str(R) else 'same-B-retained'),source_commit=g['source_commit'],source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''),gen_json=str(gj),B_sha256=d['B_sha256'],canonical_sha256=d['canonical_sha256'],loaded_source_commit=c['source_commit'],loaded_source_diff=loaded.get('source_diff',''),loaded_gen_json=c['gen_json'],loaded_B_sha256=fullhash(c['object']),verify_commit=c['verify_commit'],loader_json=c['loader_json'],verifier_log=c['verifier_log'],rc=v['rc'],B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='),task_receipt=c['receipt'])
    for z in known:
     if z['post']==post:z['current_refresh']='same-B-accepted' if v['status']=='accepted' else 'current-B-refused'
   elif d['mode']=='generation-error':x.update(refresh_state='generation-error',refresh_error=g.get('error',''))
   else:x['refresh_state']='pending-first-load'
 # A pending refresh keeps its old source-specific outcome. No pending request receives a new verdict.
 x.setdefault('refresh_error','')
 for field in ('gen_json','loaded_gen_json'):
  p=x.get(field)
  if p and Path(p).is_file():genrecords[p]=js(p)
 if x.get('loader_json'):loadrecords[x['loader_json']]=js(x['loader_json'])
 rows.append(x)
assert len(rows)==len({x['post'] for x in rows})==391
fields=list(dict.fromkeys(k for r in rows for k in r));tsv('verdicts.tsv',rows,fields);tsv('task-accepted-ledger.tsv',known)
counts=[]
for app in sorted({x['app'] for x in rows}):
 xs=[x for x in rows if x['app']==app];c=dict(application=app,requests=len(xs),baseline_accepted=sum(x['20261202-baseline']=='accepted' for x in xs),before_accepted=sum(x['before_1140Z']=='accepted' for x in xs),before_loaded=sum(x['before_1140Z'] in ('accepted','refused') for x in xs),accepted=sum(x['status']=='accepted' for x in xs),refused=sum(x['status']=='refused' for x in xs),generation_errors=sum(x['status']=='generation-error' for x in xs),loader_errors=sum(x['status']=='load-error' for x in xs),without_P=sum(x['status']=='without-P' for x in xs),refresh_selected=sum(x['post'] in selected for x in xs),refresh_completed=sum(x['refresh_state'] in ('same-B-retained','changed-B-first-load') for x in xs),pending_generation=sum(x['refresh_state'] in ('pending-generation','generation-error') for x in xs),refresh_generation_errors=sum(x['refresh_state']=='generation-error' for x in xs),pending_first_load=sum(x['refresh_state']=='pending-first-load' for x in xs),task_accepted=sum(z['app']==app for z in known));c['loaded']=c['accepted']+c['refused'];counts.append(c)
counts.append(dict(application='Total',**{k:sum(c[k] for c in counts) for k in counts[0] if k!='application'}));tsv('counts.tsv',counts)
trans=[]
for x in rows:
 for label,before in [('20261202-baseline',x['20261202-baseline']),('20261203T1140Z',x['before_1140Z'])]:
  if before!=x['status']:trans.append(dict(comparison=label,app=x['app'],post=x['post'],before=before,after=x['status'],source_commit=x['source_commit'],loaded_source_commit=x['loaded_source_commit'],task_receipt=x['task_receipt']))
tsv('transitions.tsv',trans)
lines=['# Source-specific verdict transitions','']
for label in ('20261202-baseline','20261203T1140Z'):
 for before,after in [('refused','accepted'),('accepted','refused')]:
  xs=[x for x in trans if x['comparison']==label and (x['before'],x['after'])==(before,after)];lines.extend([f'{label}: {before} to {after}: {len(xs)}.',''])
  for app in sorted({x['app'] for x in xs}):lines.append(app+': '+', '.join(x['post'] for x in xs if x['app']==app))
  lines.append('')
(O/'transitions.md').write_text('\n'.join(lines)+'\n')
groups=defaultdict(list)
for x in rows:
 if x['status'] in ('refused','generation-error','load-error'):groups[x['app'],x['status'],x['error']].append(x['post'])
lines=['# First checker errors for the source-specific retained snapshot','']
for (app,status,error),posts in sorted(groups.items()):lines.extend([f'## {app}; {status}; {len(posts)}','',error,'',', '.join(posts),''])
(O/'groups.md').write_text('\n'.join(lines)+'\n')
(O/'generation.jsonl').write_text(''.join(json.dumps(dict(gen_json=p,generation=g),sort_keys=True)+'\n' for p,g in sorted(genrecords.items())))
(O/'loader-records.jsonl').write_text(''.join(json.dumps(dict(loader_json=p,record=g),sort_keys=True)+'\n' for p,g in sorted(loadrecords.items())))
reqs={l.split('\t')[2]:l for l in (G/'requests.tsv').read_text().splitlines()}
for name,state in [('remaining-generation.tsv','pending-generation'),('pending-loads.tsv','pending-first-load')]:
 (O/name).write_text(''.join(reqs[x['post']]+'\n' for x in rows if x['refresh_state']==state or (state=='pending-generation' and x['refresh_state']=='generation-error')))
for name in ('index.py','enrich.py','compare.py','report.py','retained-index.json','unresolved-index.json','decisions.jsonl','comparison-counts.json','comparison.log','load-ready.py','validate.py'):
 shutil.copyfile(R/name,O/name)
for name in ('source-commit.txt','verify-commit.txt','compiler.sha256','verification.sha256','load-attempted.txt','load-tools-001.json','generate.sh'):
 shutil.copyfile(G/name,O/('xcensus12-'+name))
total=counts[-1];stamp=datetime.datetime.now(datetime.timezone.utc);source=(G/'source-commit.txt').read_text().strip()
lines=['# x86 per-program census refresh continuation','',f'Snapshot {stamp.isoformat()}. This is a partial refresh of the 202 checker refusals in census 34201beeb3 (20261203T1140Z). Generation records are in /workspaces/kprog-raw/xcensus12 at source {source}. New comparison records and this receipt are in {R}.','', '| Application | 12-02 accepted | 1140Z accepted/loaded | Retained/new snapshot accepted/loaded | Refresh complete/selected | Pending generation | Generation failures | Pending first load |','|---|---:|---:|---:|---:|---:|---:|---:|']
for c in counts:lines.append(f"| {c['application']} | {c['baseline_accepted']} | {c['before_accepted']}/{c['before_loaded']} | {c['accepted']}/{c['loaded']} | {c['refresh_completed']}/{c['refresh_selected']} | {c['pending_generation']} | {c['refresh_generation_errors']} | {c['pending_first_load']} |")
lines.extend(['', 'Pending refreshes carry their preceding source-specific verdict and its generation/loader provenance. They are not outcomes for the new B. verdicts.tsv separates refresh_state, refresh_source_commit and refresh_gen_json from the object and source of the recorded verdict. The snapshot is not a completed census of current master.', '',f"The retained index covers {len(index)} object/verdict pairs across {len(by)} requests, including all tracked x86 task receipts and prior census receipts. Each completed generated B is compared with its newest indexed retained object and all other indexed objects for that request through bsame.py canonical digests. Twelve xcensus12 loads already performed are preserved. New loads in this continuation: {len(list(R.glob('load-tools-*.json')))} batches. Each pending-first-load B differs from every indexed retained B. No existing B is reloaded.", '',f"The source-specific task acceptance ledger has {len(known)} requests with an accepted retained B. task-accepted-ledger.tsv names those objects, source commits, load utility and receipts. It is distinct from the refresh outcome table; its pending requests still need comparison against the generated current B. The accepted post-MbcWYu and post-xphN8u records from xmisc13 are incorporated directly: their generation source equals this refresh source, both are outside the selected checker refusals, and no new load is required.", '', 'Both historical BCC losses, post-12BpXc and post-hrK7nx, were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. xcensus6/README.md and points.jsonl retain the bisection, refusing register windows, and all-25 BCC fix batch. Their 1140Z verdicts remain accepted, processed 6822, stack 48. This continuation needs no production repair for these already resolved regressions.', '', 'post-JnVyYp retains its 1140Z generation cause: timeout after 7200.1 seconds at 10bc606d7d8e499568df55f2004dc3906a2ffda0. Its separate 0600Z attempt ended when llc-18 packed-MIR emission exceeded the configured 4096-byte BPF stack limit. Both generation records are preserved by those census receipts. It is outside the 202 checker-refused requests selected for this refresh.', '', 'transitions.md lists gains and losses against 12-02 and 1140Z. groups.md lists every retained refusal by first checker error and application. vlog-summary.tsv records the one-line summaries, B index and processed instructions before any refusal-log diagnosis. generation.jsonl and loader-records.jsonl preserve the evidence used. The three unresolved historical index references in unresolved-index.json have no retained B at their old baseline paths; each request has other retained objects indexed. They are not assigned a new load based on the missing baseline object.', '', 'The worktree TTL removal around 22:26Z ended access to the generation source while the inherited dispatcher remained active. Refresh generation-error rows retain the exact missing-file cause and preceding source-specific verdict; they are listed again in remaining-generation.tsv. No checker load was attempted for them.\n\nProduction changes: zero. Verification utility for the twelve inherited loads: 2bd897813666ac8b475ef08c9d874681cc8c03e8, with exact before/after hashes in xcensus12-load-tools-001.json. Each retained verdict keeps its original utility commit.'])
(O/'README.md').write_text('\n'.join(lines)+'\n')
pids={}
for name in ('generation','generation-worker','comparison','load'):
 p=G/(name+'.pid')
 if p.is_file():
  pid=int(p.read_text());stat=Path(f'/proc/{pid}/stat');pids[name]=dict(pid=pid,state=stat.read_text().split()[2] if stat.exists() else 'exited')
remaining=[b for b in base if b['post'] in selected and (b['post'] not in ds or ds[b['post']]['mode']=='generation-error')];seconds=sum(js(b['gen_json']).get('seconds',0) for b in remaining);hours=seconds/7200;estimate=stamp+datetime.timedelta(hours=hours)
result=f'''# Continuation state

Snapshot: {stamp.isoformat()}. Refresh completed {total['refresh_completed']}/202; pending generation {total['pending_generation']}; generated B pending first load {total['pending_first_load']}.

Exact next step: preserve every completed xcensus12 generation attempt and gen.json file. Run python3 {R}/index.py, enrich.py, then compare.py as separate file invocations with stdin /dev/null before any new load, so the retained index includes receipts landed since this snapshot. Keep matching verdicts. Load each remaining different B once through kprog/verify/run_guest.sh with a new verdict directory and an append-only attempt ledger, using source/utility hashes. At most two generation or load workers together and 4 GiB task memory are available; check the live PID states below before scheduling workers. This continuation did not interrupt the inherited generator. The predecessor load and comparison controllers have exited. Do not restart xcensus12/load-batches.py: its limited receipt index omitted later accepted task outcomes.

After the inherited generator exits, run setsid nohup python3 {R}/load-ready.py > {R}/load.log 2>&1 < /dev/null & and record its PID. It refreshes the complete receipt index, compares every generated B, excludes all prior canonical load attempts, records a first-attempt ledger and utility hashes, loads the distinct changed objects once, and updates index/compare/report. It declines to start while the inherited generator is active. Read one-line vlog.py summaries before a refusing register window. The current pending request list is pending-loads.tsv, remaining generation list remaining-generation.tsv. Raw evidence stays in /workspaces/kprog-raw/xcensus12; continuation scripts and receipt are in {R}.

Background PIDs: {json.dumps(pids)}. Estimate from retained generation durations at two workers: {hours:.1f} hours remaining, generation finish near {estimate.isoformat()}; loads follow. This is an estimate, not a completion deadline. The xcensus12 worktree, created around 19:25Z, was removed at its three-hour TTL around 22:26Z. Generation records after removal contain the exact missing trusted_service.py path and empty source/tool identities. These are recorded refresh generation errors; the preceding source-specific checker verdicts remain retained. Regenerate remaining-generation.tsv in a new task worktree at master, writing into a new generation directory and preserving all prior attempts. Keep all completed objects and every existing load record. The generator was inherited and is not stopped by this continuation. Its source worktree is now absent. The remaining generation estimate is for a new worktree; it does not predict completion of the broken dispatcher.

Receipt commit only. No production change. The historical BCC fix and post-JnVyYp generation cause are in README.md. Full current-master census completion remains pending generation and first loads.
'''
if not Path('/proc/2829318/stat').exists():
 result += """
The inherited generation dispatcher and launcher have exited. generation.rc is 1. All 202 attempts finished: 64 generated B, 138 generation errors. There are no remaining background processes for this task. The 23 matching B keep their retained verdicts; 41 different B need first loads. All 138 generation-error requests need generation in a new task worktree; keep their error records. Start the next session with load-ready.py for the 41 valid changed B, then remaining-generation.tsv for regeneration.
"""
(O/'result.md').write_text(result)
files=[p for p in O.iterdir() if p.is_file() and p.name!='file-sha256.tsv'];tsv('file-sha256.tsv',[dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(files)])
print((O/'counts.tsv').read_text());print(result)
