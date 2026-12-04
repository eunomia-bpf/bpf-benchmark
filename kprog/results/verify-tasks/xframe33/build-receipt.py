from pathlib import Path
import csv,json,shutil,subprocess,datetime,collections
R=Path('/workspaces/kprog-raw/xframe33');D=Path('/workspaces/repository/kprog/results/verify-tasks/xframe33');W=Path('/var/tmp/kprog-worktrees/kprog-xframe33')
D.mkdir(parents=True,exist_ok=True)
now=datetime.datetime.now(datetime.timezone.utc).isoformat();base=json.loads((R/'before.json').read_text())
decisions={p.stem:json.loads(p.read_text()) for p in (R/'decisions').glob('*.json')};rows=[]
for old in base:
 p=old['post'];d=decisions.get(p,{});rows.append(dict(post=p,app=old['app'],before=old['before'],after='accepted' if d.get('verdict')=='accepted' else old['before'],candidate_status=d.get('verdict','pending' if p in ['post-MtIuQx','post-6yvtCV'] else 'not-generated'),candidate_mode=d.get('mode',''),candidate_B=d.get('object',''),candidate_log=d.get('log',''),retained_source=old.get('source_commit',''),retained_B=old.get('object',''),retained_log=old.get('log',''),retained_cause=old.get('cause',''),retained_instruction=old.get('instruction','')))
with (D/'programs.tsv').open('w') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');writer.writeheader();writer.writerows(rows)
counts=[]
for app in sorted({r['app'] for r in rows}):
 rs=[r for r in rows if r['app']==app];counts.append(dict(application=app,total=len(rs),before_accepted=sum(r['before']=='accepted' for r in rs),before_refused=sum(r['before']=='refused' for r in rs),after_accepted=sum(r['after']=='accepted' for r in rs),after_refused=sum(r['after']=='refused' for r in rs),candidate_accepted=sum(r['candidate_status']=='accepted' for r in rs),candidate_refused=sum(r['candidate_status']=='refused' for r in rs),candidate_pending=sum(r['candidate_status']=='pending' for r in rs)))
with (D/'application-counts.tsv').open('w') as f:
 writer=csv.DictWriter(f,fieldnames=list(counts[0]),delimiter='\t');writer.writeheader();writer.writerows(counts)
for name in ['before.json','slot-ranking.json','source-commit.txt','source.patch','generate.sh','load-pilots.py','tag-equivalence.c','tag-equivalence.log','binding-correction-stop.json','vlog-summary.tsv','verify-source.json','generate.exit','load.exit','ready-load.log']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for pattern in ['*-frame.json','*-frame-choices.json','frame-choice-progress.json','candidate-frame-inventory.json','index-audit-*.json']:
 for p in R.glob(pattern):shutil.copyfile(p,D/p.name)
for post,d in decisions.items():
 (D/('decision-'+post+'.json')).write_text(json.dumps(d,indent=2))
 if d.get('mode')=='first-load' and Path(d.get('log','')).is_file():shutil.copyfile(d['log'],D/(post+'.log.gz'))
status=subprocess.check_output(['ps','-eo','pid=,ppid=,stat=,rss=,etime=,args='],text=True).splitlines();root=int((R/'generate.pid').read_text());records=[]
for line in status:
 s=line.split(None,5)
 if len(s)==6:records.append(dict(pid=int(s[0]),ppid=int(s[1]),stat=s[2],rss_kb=int(s[3]),elapsed=s[4],command=s[5]))
owned={root}
while True:
 grown=owned|{r['pid'] for r in records if r['ppid'] in owned}
 if grown==owned:break
 owned=grown
active=[r for r in records if r['pid'] in owned];state=dict(snapshot=now,source=(R/'source-commit.txt').read_text().strip(),worktree=str(W),generation_root_pid=root,active_processes=active,decisions=list(decisions),estimated_finish='2026-12-04T11:55:00Z; generation estimate, inspect live state')
(D/'state.json').write_text(json.dumps(state,indent=2));shutil.copyfile(__file__,D/'build-receipt.py')
summary='; '.join(f"{x['application']} {x['before_accepted']}/{x['total']} -> {x['after_accepted']}/{x['total']} accepted" for x in counts)
(D/'README.md').write_text(f'''# Packed x86 tag storage\n\nCandidate source {state['source']} is committed in task worktree {W}. The production delta is +12/-12 across kprog/verifier_range_shaping.h and kprog/x86/x86_sim_inline.h: eight four-bit tags per 32-bit word, with matching inline pointer element types. Each tag keeps its previous numeric value. The native P, standard checker and kernel have zero changes.\n\nThe xframe30 inventory ranks constant-store-dominated objects first (437 bytes for post-MtIuQx and 496 bytes for post-6yvtCV). Every such slot also has other producers, so there are zero pure-constant slots in either inventory. The next targeted class is packed OR results: 256 bytes in the Tetragon pilot. slot-ranking.json retains dominant-producer byte counts, distinct from final frame bytes. A UBSan-enabled storage equivalence check passed 68,689,920 comparisons over 1 through 129 logical cells.\n\n{summary}. programs.tsv preserves all 55 named requests, inherited sources and causes. post-JnVyYp also has an incoming generation-error record alongside its retained refusal. Pilot frame JSON files measure direct R10 access depth before a claim or load. Each changed B is compared with bsame.py, claimed, loaded once if permitted, and added to the shared verdict index.\n\nThe first generation attempt was stopped before any load to make the inline tag binding element type match its new storage type. binding-correction-stop.json records only the owned process tree. The replacement generation uses committed source {state['source']}; attempt-unbound preserves the earlier outputs under the raw directory. Prior xframe31 and xframe32 candidates were saved by wt.sh drop before this task worktree was created.\n''')
result=f'''Snapshot {now}. Production source {state['source']} remains in {W}; task name for wt.sh is xframe33. Raw output {R}.\n\n{summary}. Completed pilot decisions: {json.dumps({p:dict(verdict=d.get('verdict'),mode=d.get('mode'),frame=d.get('frame')) for p,d in decisions.items()})}.\n\nGeneration root PID {root}. Active descendant PIDs: {', '.join(str(r['pid']) for r in active)}. Estimated completion 2026-12-04T11:55Z. state.json contains exact process commands and elapsed times. The worktree was created around 11:19Z; its three-hour boundary is around 14:19Z.\n\nExact next step: inspect generate.exit, load.exit, decisions/, and the short tail of generate.log in the raw directory. Leave the committed generator source fixed while generation is active. generate.sh invokes load-pilots.py after successful generation; that driver locks load.lock, skips completed decisions, measures direct frame bytes before loading, compares against the latest retained B with bsame.py, claims through vindex, loads each changed B once and indexes the verdict. It never reloads an indexed B. If one pilot is ready while the other is generating, one invocation of load-pilots.py can handle the ready pilot under the same lock.\n\nIf a pilot gains acceptance, generate only the remaining named refusals from programs.tsv, compare and load each changed B once, then land using wt.sh land xframe33. Retained acceptances keep their verdicts without generation or loading. If neither pilot gains, drop xframe33 after both decisions are durable and indexed; preserve each source/B verdict and choose the next storage reduction from slot-ranking.json, the frame JSON files, kprog/verifier_range_shaping.h and kprog/verifier_shaping.py. Refresh this receipt with python3 {R}/build-receipt.py, then commit explicit receipt files through coordinator/csub/commit.sh.\n'''
(D/'result.md').write_text(result);print(json.dumps(dict(snapshot=now,counts=counts,decisions=list(decisions),active=len(active))))
