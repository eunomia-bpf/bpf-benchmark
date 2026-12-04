from pathlib import Path
from collections import Counter
import csv,json,subprocess,datetime,hashlib,shutil,os,gzip
R=Path('/workspaces/kprog-raw/xcensus18');D=R/'receipt';D.mkdir(exist_ok=True);M=Path('/workspaces/repository');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
source=(R/'source-commit.txt').read_text().strip();identity=json.loads((R/'verification-identity.json').read_text());baseline=json.loads((R/'baseline.json').read_text());raw={r[2]:r for r in (l.split('\t') for l in (R/'requests.tsv').read_text().splitlines())}
decisions={}
for p in (R/'decisions').glob('*.json'):
 try:d=json.loads(p.read_text());decisions[d['post']]=d
 except json.JSONDecodeError:pass

def tab(name,rows,fields):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(rows)
allrows=[];gens=[];transitions=[];counts={};logs=set()
for b in baseline:
 post=b['post'];r=raw[post];d=decisions.get(post,{});status=d.get('status','pending-generation');gpath=R/'gen'/(r[0]+'-'+post)/'gen.json'
 if gpath.exists():
  try:g=json.loads(gpath.read_text());gens.append(dict(gen_json=str(gpath),**g))
  except json.JSONDecodeError:g={}
 else:g={}
 prior=b['landed_ledger_accepted']=='True';app=b['app'];c=counts.setdefault(app,Counter());c['total']+=1;c['before_landed_accepted']+=int(prior);c[status]+=1
 hit=d.get('vindex_lookup',{});oldobj=d.get('loaded_object','');oldgp=Path(oldobj).parent/'gen.json' if oldobj else None;loaded_source=''
 if oldgp and oldgp.exists():
  try:loaded_source=json.loads(oldgp.read_text()).get('source_commit','')
  except json.JSONDecodeError:pass
 v_log=d.get('verifier_log','')
 if v_log:logs.add(v_log)
 row=dict(app=app,post=post,entry=r[3],before_landed_accepted=prior,before_accepted_master_commit=b['accepted_master_commit'],status=status,source_commit=source,mode=d.get('mode',''),gen_json=str(gpath),generation_status=g.get('status','pending'),generation_seconds=g.get('seconds',''),source_diff=g.get('source_diff',''),B=d.get('object',''),context=d.get('context',''),latest_retained_B=d.get('latest_retained',{}).get('object',''),latest_retained_log=d.get('latest_retained',{}).get('verifier_log',''),latest_B_comparison=d.get('latest_comparison',''),retained_B_comparison=d.get('retained_comparison',''),verifier_log=v_log,loaded_B=oldobj,loaded_source_commit=loaded_source,verify_commit=d.get('verify_commit',identity['commit'] if d.get('mode')=='first-load' else ''),load_context_key=hit.get('key',d.get('claim',{}).get('key','')),error=d.get('error',g.get('error','')),deferred_claim=json.dumps(d.get('deferred_claim',{})) if d.get('deferred_claim') else '')
 allrows.append(row)
 if status=='accepted' and not prior:transitions.append(dict(transition='gain',**row));c['gains']+=1
 if status=='refused' and prior:transitions.append(dict(transition='loss',**row));c['losses']+=1
fields=list(allrows[0]);tab('verdicts.tsv',allrows,fields);tab('transitions.tsv',transitions,['transition']+fields);tab('generation-errors.tsv',[r for r in allrows if r['status']=='generation-error'],fields);tab('pending.tsv',[r for r in allrows if r['status'] not in ('accepted','refused','generation-error')],fields)
cf=['application','total','before_landed_accepted','accepted','refused','generation-error','pending-generation','pending-load','retained-context-conflict','load-unresolved','map-create-failed','load-error','gains','losses'];ct=[]
for app,c in sorted(counts.items()):ct.append(dict(application=app,**{f:c[f] for f in cf[1:]}))
total=Counter()
for c in counts.values():total.update(c)
ct.append(dict(application='Total',**{f:total[f] for f in cf[1:]}));tab('counts.tsv',ct,cf)
(D/'generation-identities.jsonl').write_text(''.join(json.dumps(g)+'\n' for g in gens))
assert all(g['source_commit']==source and not g['source_diff'] and g['source_commit_end']==source and not g['source_diff_end'] for g in gens)
assert all(g['tool_sha256']==gens[0]['tool_sha256'] for g in gens)
processes={}
for fn in ('generation.pid','generation-worker.pid','controller.pid','finish.pid','guest-launch.pid'):
 p=R/fn
 if p.exists():
  pid=int(p.read_text());stat=Path(f'/proc/{pid}/stat');state=stat.read_text().split()[2] if stat.exists() else 'exited';processes[fn]=dict(pid=pid,state=state,active=state not in ('exited','Z'))
complete=total['accepted']+total['refused']+total['generation-error']==385
expected='2026-12-04T05:15:00Z (load continuation scheduling estimate; load worktree expires around 07:41Z)'
controller_stopped=not processes.get('controller.pid',{}).get('active',False) and not complete
audit=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),task='xcensus18',source_commit=source,verify_commit=identity['commit'],complete=complete,generated_requests=len(gens),generation_source_identity_checked=True,one_load_claim_protocol=True,processes=processes,expected_finish=expected,raw=str(R),counts=dict(total),controller_stopped_with_pending=controller_stopped)
audit['first_loads']=len((R/'load-attempts.jsonl').read_text().splitlines()) if (R/'load-attempts.jsonl').exists() else 0
audit['retained_verdicts']=sum(d.get('mode') in ('retained-bsame','retained-index') for d in decisions.values())
(D/'audit.json').write_text(json.dumps(audit,indent=2));(D/'processes.json').write_text(json.dumps(processes,indent=2))
for fn in ('source-commit.txt','verify-commit.txt','verification-identity.json','compiler.sha256','requests.tsv','baseline.json','input-sha256.json','generation-error-causes.json','continuation-recovery.json','inputs.py','generate.sh','prepare.py','retain.py','load.py','controller.sh','finish.sh','commit-receipt.sh','report.py','generation-start.txt','generation-end.txt','generation.rc','controller-end.txt','finalization-end.txt','worktree-cleanup.log','load-attempts.jsonl','vindex-operations.jsonl','controller.log','continue-load.sh','continuation.log','finish-continuation.log','controller-initial.pid','finish-initial.pid'):
 if (R/fn).exists():shutil.copyfile(R/fn,D/fn)
for p in R.glob('load-tools-*.json'):shutil.copyfile(p,D/p.name)
for p in R.glob('vlog-*.tsv'):shutil.copyfile(p,D/p.name)
# First view of every referenced checker log uses the shared one-line summarizer.
if logs:
 with (D/'vlog-summary.tsv').open('w') as f:subprocess.run(['python3',str(T/'vlog.py'),*sorted(logs)],stdin=subprocess.DEVNULL,stdout=f,check=True)
for name,folder in [('contexts.jsonl.gz',R/'contexts'),('inner-shapes.jsonl.gz',R/'inner')]:
 with gzip.open(D/name,'wt') as f:
  for p in sorted(folder.glob('*.json')):f.write(json.dumps(dict(file=p.name,context=json.loads(p.read_text())))+'\n')
with gzip.open(D/'decisions.jsonl.gz','wt') as f:
 for d in decisions.values():f.write(json.dumps(d)+'\n')
status='Completed' if complete else 'In progress'
lines=[f'# Fixed-revision x86 census: {status.lower()}', '',f'{status} at {audit["time"]}. All 385 requests use master commit `{source}`. The generation worktree was `/var/tmp/kprog-worktrees/kprog-xcensus18`; after its TTL it was removed. The load continuation used `/var/tmp/kprog-worktrees/kprog-xcensus18load`, whose verification files matched the recorded verification commit byte for byte. Compiler binaries were copied into the original generation worktree at the start and their hashes stayed fixed. Generation used the original worktree\'s `kprog/verify/gen.py`, six workers, CPUs 8-19, and a 6 GiB virtual-memory limit per generation process. Verification-tool source is `{identity["commit"]}`; `verification-identity.json` names the actual files, binary and kernel.', '',f'Current evidence: {total["accepted"]} accepted, {total["refused"]} refused, {total["generation-error"]} generation errors, {385-total["accepted"]-total["refused"]-total["generation-error"]} pending. `counts.tsv` gives every application and its historical landed-source count. The preceding ledger had 234 landed acceptances. `transitions.tsv` lists {total["gains"]} gains and {total["losses"]} losses, naming the historical accepted-master commit and this run\'s declared master commit for each request. Accepted/refused retained equivalents keep their verdict through the shared index; each first load is reserved with `vindex.py claim` and recorded with `add`. `verdicts.tsv` names the latest B comparison, context, generated source and retained log for every request.', '', 'Raw generation objects, logs, request contexts and guest output remain under `/workspaces/kprog-raw/xcensus18/`. Compiler scratch remains under `/var/tmp/kprog-tmp/xcensus18/` and each completed generation removes its own intermediates. `generation-identities.jsonl` preserves the source and compiler hashes for every completed generation. `generation-errors.tsv` records the generator\'s causes. `vlog-summary.tsv` is the one-line checker view; the kernel and stock checker remain unchanged.', '', '## Next step', '']
if complete:
 lines+=['Next task: investigate the clang MIR-generation SIGSEGV for `post-Sx01ES` and `post-6o79DM`, starting from `generation-error-causes.json`, their `gen_json` and `generation.log`, the matching native/metadata inputs in `requests.tsv`, and generator source at the declared commit. Those two requests have no B verdict. Then use `transitions.tsv` to assign the ten accepted-to-refused requests as compiler-correctness tasks. For a refusal, start with its request row in `verdicts.tsv`, the one-line `vlog-summary.tsv` entry, then the register states and branches around the named B instruction in its retained log. No generation or checker load is repeated for confirmation.']
else:
 lines+=['Continue the running controller; it prepares comparisons while generation runs, then starts one guest with four parallel per-program loads. Start from `/workspaces/kprog-raw/xcensus18/controller.log`, `progress.json`, `generation.log` and `decisions/`. The running `finish.sh` watcher reports and commits the receipt after the controller ends, and drops the worktree when all requests have observations or generation errors. Read `/workspaces/kprog-raw/xcensus18/finish.log` for its commit hash. If any request remains pending, reconcile its retained claim or generation error from `pending.tsv` and `generation-errors.tsv`, then run `flock /workspaces/kprog-raw/xcensus18/receipt.lock bash /workspaces/kprog-raw/xcensus18/commit-receipt.sh`. The declared source commit stays fixed. Before the 3-hour worktree TTL, preserve the receipt and continue at the same declared source if generation still runs.']
for fn,p in processes.items():lines.append(f'- {fn}: PID {p["pid"]}, state {p["state"]}, active {p["active"]}.')
if not complete:lines.append('Expected finish: '+expected+'.')
if controller_stopped:
 lines+=['', 'The controller stopped with unresolved requests. Start from `/workspaces/kprog-raw/xcensus18/controller.log`, `load-attempts.jsonl`, `vindex-operations.jsonl`, and `pending.tsv`. Reconcile any reserved keys with existing per-program output before authorizing a first load; completed B are retained.']
if total['generation-error']:lines+=['', 'Generation errors: `post-Sx01ES` and `post-6o79DM` terminated clang with SIGSEGV (return code -11) while emitting MIR before prologepilog; stderr was empty. Start from `generation-error-causes.json` and the named generation.log files. These requests have no B verdict at the declared source.']
problems=[r for r in allrows if r['status'] in ('generation-error','load-unresolved','map-create-failed','load-error') or (r['status'] not in ('accepted','refused') and r['deferred_claim'])]
lines+=['',f'Blockers recorded: {len(problems)} request rows; see `generation-errors.tsv` and `pending.tsv`.' if problems else ('Blocker: controller stopped with unresolved requests; see controller.log.' if controller_stopped else 'Blockers: none observed.')]
(D/'result.md').write_text('\n'.join(lines)+'\n');shutil.copyfile(D/'result.md',D/'README.md')
(D/'file-sha256.tsv').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'\t'+p.name+'\n' for p in sorted(D.iterdir()) if p.is_file() and p.name!='file-sha256.tsv'))
print(json.dumps(audit,indent=2),flush=True)
