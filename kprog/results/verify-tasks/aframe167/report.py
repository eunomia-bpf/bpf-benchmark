from pathlib import Path
import csv,json,collections,datetime,subprocess,sys,shutil
R=Path('/workspaces/kprog-raw/aframe167');D=Path('/workspaces/repository/kprog/results/verify-tasks/aframe167');D.mkdir(parents=True,exist_ok=True)
b=json.loads((R/'before.json').read_text());rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};jobs=json.loads((R/'jobs.json').read_text());source=(R/'source-commit.txt').read_text().strip();verify=(R/'verify-commit.txt').read_text().strip();rows={k:v.split('\t') for k,v in b['requests'].items()}
baseline=set(b['retained_acceptances']);carried=baseline|set(b['carried_acceptances']);after=carried|{k for k,v in rec.items() if v['status']=='accepted'};actual=[x for x in rec.values() if x.get('mode')=='one-changed-B-load'];counts=collections.Counter(x['status'] for x in rec.values());counts['pending-generation']=len(b['selected'])-len(rec);complete=(R/'driver.done').exists();now=datetime.datetime.now(datetime.timezone.utc).isoformat();started=datetime.datetime.fromisoformat(b['time']);end=started+datetime.timedelta(minutes=150);guard=started+datetime.timedelta(minutes=160)
assert set(rec)<=set(b['selected'])
with (D/'counts.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['application','aframe161_before_accepted','task_start_accepted','after_accepted','total'])
 for app in sorted({v[1] for v in rows.values()}):
  keys={k for k,v in rows.items() if v[1]==app};w.writerow([app,len(keys&baseline),len(keys&carried),len(keys&after),len(keys)])
 w.writerow(['all',len(baseline),len(carried),len(after),len(rows)])
with (D/'programs.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['request','application','source_commit','status','seconds','comparison','claim_rc','mode','B','previous_B','log'])
 for k in b['selected']:
  x=rec.get(k,{});p=R/'gen'/k/'gen.json';g=json.loads(p.read_text()) if p.exists() else {}
  w.writerow([k,rows[k][1],source,x.get('status','pending-generation'),g.get('seconds',''),x.get('comparison',''),x.get('claim_rc',''),x.get('mode',''),x.get('B',''),x.get('previous_B',b['previous'][k]['object']),x.get('log','')])
generations={}
for k in b['selected']:
 p=R/'gen'/k/'gen.json'
 if p.exists():generations[k]=json.loads(p.read_text())
(D/'generations.json').write_text(json.dumps(generations,indent=2)+'\n')
for name in ['before.json','records.json','jobs.json','source-commit.txt','verify-commit.txt','prior-generation.tsv','stage-history.jsonl','generate.rc','generate.log','driver.log','worktree-removed.txt','pipeline-error.txt']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for name in ['prepare.py','generate.sh','driver.py','load.py','server.py','report.py','stages.py','cleanup-guard.py']:shutil.copyfile(R/name,D/name)
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')};(D/'processes.json').write_text(json.dumps(pids,indent=2)+'\n')
# Preserve compact summaries and exact first-refusal instruction indexes only.
with (D/'verdict-summary.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['request','status','mode','vlog_summary','log'])
 for k,x in rec.items():
  if x['status'] not in ('accepted','refused'):continue
  p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',x['log']],stdin=subprocess.DEVNULL,capture_output=True,text=True);p.check_returncode()
  (D/(k+'.vlog.txt')).write_text(p.stdout+p.stderr);w.writerow([k,x['status'],x.get('mode',''),p.stdout.strip(),x['log']])
text=f'''Arm64 incomplete-generation continuation aframe167

Snapshot {now}. Generation source {source} is pinned landed master; verification source {verify}. Production changes: zero. The cohort is exactly the 24 Tetragon requests in aframe164/generation-incomplete.json. None has an indexed retained acceptance at setup. All other requests have zero generation and zero load here. aframe163's driver ended before the reboot with its receipt committed, 56 generation results, 41 first loads, and zero pending generation; its review is outside this cohort.

The earlier 7200-second timeout surrounded the entire 66-request generation batch, with two workers. The 24 remaining requests had two empty destination directories and 22 absent directories, with no gen.json. It does not establish 24 individual generation timeouts. Its 24 completed Tetragon generations took median 493.3 seconds, maximum 972.6 seconds. At three workers the median-based estimate for this 24-request batch is about 66 minutes. These are generation elapsed times, not application timing runs. prior-generation.tsv preserves each request's directory evidence.

This continuation grants the 24-request batch 9000 seconds (150 minutes), with the existing 7200-second per-request timeout. Three generation workers run on CPUs 8-19, each under the inherited 6 GiB virtual memory limit. Guest loads run outside that limit in 16 GiB guests. gen.json and generations.json record each completed request's elapsed seconds; stage-history.jsonl and stage-evidence/ retain compiler stages and command/log snapshots every five seconds under the raw directory if generation exceeds its budget. Compiler intermediates are under /var/tmp/kprog-tmp/aframe167/build and are removed per request. Generation, dispatch and collection logs remain under {R}.

A completed B is compared with its most recent indexed retained B using bsame.py; when that object is absent, the canonical digest is compared with the indexed retained digest. Same B retains its verdict without a load. A changed B uses vindex claim: 0 retained, 1 reserved and dispatched for one first load, 3 busy and skipped. Each actual load is summarized with vlog.py and durably added to the index. Transfer manifests and result identities bind B, input, verifier binary, verification source and kernel. Every B keeps its own generating commit and verdict. Genuine checker refusals remain refused.

Current cohort states: {dict(counts)}. Actual completed first loads: {len(actual)}. Fixed aframe161 before set: {len(baseline)}/{len(rows)} accepted; task-start carried set: {len(carried)}/{len(rows)}; this snapshot: {len(after)}/{len(rows)}. The carried acceptance is Tracee post-zL9Ezm recorded in aframe162/164. counts.tsv gives all six applications and the fixed manifest denominators; completed and pending generations stay in their denominators.

Worktree: {'removed after generation and packaging' if (R/'worktree-removed.txt').exists() else '/var/tmp/kprog-worktrees/kprog-aframe167; automatically dropped after generation and packaging'}. Generation deadline {end.isoformat()}; lifecycle guard deadline {guard.isoformat()}, within three hours of creation. Background PID records: {pids}. The transfer server runs on 10.42.1.21:20167. Spark workers run under /home/yunwei37/kprog-verify/aframe167 and record worker.pid and worker.log. Expected generation completion is around {(started+datetime.timedelta(minutes=66)).isoformat()}; load completion depends on changed-bytecode checker work. No background process from the previous container is resumed.

Exact next step: {'Read programs.tsv, generations.json and verdict-summary.tsv; route refused requests using their first B instruction and retained logs. Any generation error has its elapsed time and stage evidence. Busy claims remain with their owning tasks.' if complete else 'Continue collection from generate.rc, driver.log, records.json, jobs.json and results/ under /workspaces/kprog-raw/aframe167. The running driver compares completed B, dispatches only reserved first loads, indexes results, drops the worktree, refreshes this receipt and commits it. Preserve completed generations, claims and indexed verdicts; resume only unfinished collection if interrupted.'}

Blockers: {(R/'pipeline-error.txt').read_text().strip() if (R/'pipeline-error.txt').exists() else 'no external blocker recorded; generation and collection are in progress' if not complete else 'none recorded'}.
'''
(D/'README.md').write_text(text);(D/'result.md').write_text(text);C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe167');C.mkdir(parents=True,exist_ok=True);(C/'result.md').write_text(text)
print('snapshot',dict(counts),'first loads',len(actual),'counts',len(baseline),len(carried),len(after),len(rows),flush=True)
if '--commit' in sys.argv:
 msg=R/'receipt-message.txt';msg.write_text('Record arm64 incomplete-generation verdicts\n' if complete else 'Record arm64 incomplete-generation continuation launch\n')
 args=['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','aframe167',str(msg),*[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]]
 with (R/('final-commit.log' if complete else 'launch-commit.log')).open('w') as f:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 p.check_returncode();print('receipt committed',flush=True)
