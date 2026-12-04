from pathlib import Path
import json,datetime,subprocess,shutil,csv,collections
R=Path('/workspaces/kprog-raw/xcensus19');D=R/'receipt';M=Path('/workspaces/repository');rel='kprog/results/verify-census-x86/20261204T0749Z-refresh';P=M/rel
subprocess.run(['python3',str(R/'report.py')],stdin=subprocess.DEVNULL,check=True)
summary=json.loads((D/'progress.json').read_text());complete=summary['controller_done'];done=sum(summary['decision_counts'].values());pending=105-done
bg={}
for n in ['generate.pid','generation-worker.pid','controller.pid','supplement.pid','guest-launch.pid']:
 p=R/n
 if p.exists():
  pid=int(p.read_text());alive=subprocess.run(['kill','-0',str(pid)],capture_output=True).returncode==0
  bg[n]=dict(pid=pid,alive=alive)
background=dict(snapshot_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),processes=bg,worktree='/var/tmp/kprog-worktrees/kprog-xcensus19',worktree_created_utc='2026-12-04T07:49:21Z',worktree_ttl_ends_utc='2026-12-04T10:49:21Z',expected_finish_utc=None,expected_finish_note='Current compiler stages are active; the two-hour task allocation ends about 09:49Z. Completion time is not established.',raw=str(R),next_script=str(R/'closeout.sh'))
(D/'background.json').write_text(json.dumps(background,indent=2))
ops=[json.loads(x) for x in (R/'vindex-operations.jsonl').read_text().splitlines()] if (R/'vindex-operations.jsonl').exists() else []
claims=[x for x in ops if x['op']=='claim' and x['rc']==1];adds=[x for x in ops if x['op']=='add' and x['rc']==0]
g=[json.loads(p.read_text()) for p in (R/'gen').glob('*/gen.json')]
source=(R/'source-commit.txt').read_text().strip()
audit=dict(source_identity_pass=all(x['source_commit']==source and not x['source_diff'] and x.get('source_commit_end',source)==source and not x.get('source_diff_end','') for x in g),generated_records=len(g),first_load_reservations=len(claims),durable_verdict_adds=len(adds),retained_acceptances=280,refresh_requests=105,population=385)
assert audit['source_identity_pass']
(D/'audit.json').write_text(json.dumps(audit,indent=2))
counts=list(csv.DictReader((D/'counts.tsv').open(),delimiter='\t'))
accepted=sum(int(x['accepted']) for x in counts)
lines=['# X86 census refresh '+('completed' if complete else 'checkpoint'),'',f"Pinned source: {source}. Retained landed acceptance: 280/385. Refresh population: 105. Snapshot acceptance: {accepted}/385.",f"Completed refresh decisions: {done}; pending generation or decision: {pending}. First-load reservations: {len(claims)}; durable verdict additions: {len(adds)}.",'', 'Per-application accepted/total before -> snapshot:']
for x in counts:lines.append(f"- {x['app']}: {x['before_accepted']}/{x['total']} -> {x['accepted']}/{x['total']}.")
lines+=['','Production changes: zero. Verification-tool revision: '+json.loads((R/'verification-identity.json').read_text())['commit']+'.','Raw data, B, contexts, generation records and checker logs: '+str(R)+'.','', 'Selection: 277 retained requests were initially extracted and 108 requests queued. Request-column aliases and indexed master records supplied eight further acceptances; five candidate-only xctxtr4 requests were excluded from landed counts and added to generation. The final retained baseline is 280 and the final refresh set is 105. selection-history.json and candidate-only-exclusions.json record this correction. The initial generation manifest is retained separately; eight queued requests are outside the final refresh set and contribute no new load.','', 'Next step: run bash '+str(R/'closeout.sh')+' after the active controller finishes. It regenerates this report, requires all 105 final decisions, drops the task worktree, publishes this receipt and commits through csub/commit.sh. Begin with background.json, progress.json, '+str(R/'controller.log')+' and '+str(R/'generate.log')+'. Reuse the running processes and existing index claims; start no replacement generation or load.','The active generation wrapper, worker, supplemental generation controller and verdict controller PIDs are in background.json. Expected finish is not yet established from the active compiler stages; the original task allocation ends about 09:49Z and worktree TTL ends 10:49:21Z.','', 'Blocker at checkpoint: generation has not completed.' if not complete else 'Generation and controller completed. Remaining verdict categories are recorded in remaining-groups.tsv.']
(D/'result.md').write_text('\n'.join(lines)+'\n');(D/'README.md').write_text('\n'.join(lines[:14])+'\n')
for n in ['publish.py','closeout.sh']:
 if (R/n).exists():shutil.copyfile(R/n,D/n)
P.mkdir(exist_ok=True)
for f in D.iterdir():
 if f.is_file():shutil.copyfile(f,P/f.name)
print('published',rel,'status',('complete' if complete else 'checkpoint'))
