from pathlib import Path
import csv,json,collections,datetime,subprocess,sys
R=Path('/workspaces/kprog-raw/aframe161');D=Path('/workspaces/repository/kprog/results/verify-tasks/aframe161');D.mkdir(parents=True,exist_ok=True)
b=json.loads((R/'before.json').read_text());rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};jobs=json.loads((R/'jobs.json').read_text());source=(R/'source-commit.txt').read_text().strip();verify=(R/'verify-commit.txt').read_text().strip();rows={k:v.split('\t') for k,v in b['requests'].items()};before=set(b['retained_acceptances']);after=before|{k for k,v in rec.items() if v['status']=='accepted'}
counts=collections.Counter(v['status'] for v in rec.values());counts['pending-generation']=len(b['selected'])-len(rec);actual=[x for x in rec.values() if x.get('mode')=='one-changed-B-load'];complete=(R/'driver.done').exists();now=datetime.datetime.now(datetime.timezone.utc).isoformat()
with (D/'counts.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['application','before_accepted','after_accepted','total'])
 for app in sorted({v[1] for v in rows.values()}):
  keys={k for k,v in rows.items() if v[1]==app};w.writerow([app,len(keys&before),len(keys&after),len(keys)])
 w.writerow(['all',len(before),len(after),len(rows)])
with (D/'programs.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['request','application','source_commit','status','comparison','mode','B','previous_B','log'])
 for k in b['selected']:
  x=rec.get(k,{});w.writerow([k,rows[k][1],source,x.get('status','pending-generation'),x.get('comparison',''),x.get('mode',''),x.get('B',''),x.get('previous_B',b['previous'][k]['object']),x.get('log','')])
for name in ('before.json','records.json','jobs.json','source-commit.txt','verify-commit.txt'):
 if (R/name).exists():(D/name).write_bytes((R/name).read_bytes())
for n in ('prepare.py','generate.sh','driver.py','load.py','server.py','report.py','cleanup-guard.py'):(D/n).write_bytes((R/n).read_bytes())
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')};(D/'processes.json').write_text(json.dumps(pids,indent=2)+'\n')
text=f'''Arm64 landed-source sweep aframe161

Snapshot {now}. Source pinned to landed master {source}; verification source {verify}. Production changes: none. Cohort: {len(b['selected'])} newest indexed refusals without any retained acceptance (48 Tetragon, 18 Tracee). Twenty-four newer refusals with an earlier indexed acceptance and twenty-six additional retained acceptances from receipts/census are excluded. All 259 retained accepted requests have zero generation and zero load in this sweep. The 349-request census combines retained index, task receipts and the recorded census. counts.tsv gives accepted / total before and after per application; pending and generation errors remain in the denominator.

Before accepted / total: {len(before)}/{len(rows)}; snapshot after: {len(after)}/{len(rows)}. Cohort states: {dict(counts)}. Actual new loads: {len(actual)}. Every different B uses the retained inputs and vindex claim (0 retained, 1 reserved for one first load, 3 busy). Equivalent B stops before a load. Twenty-seven retained object paths were already absent at setup; for these, bsame.py --digest compares the regenerated executable digest with the retained indexed B_digest. Each B retains its own verdict and generation commit. Actual-load summaries are saved beside guest logs using vlog.py. Raw evidence remains under {R}.

Two generation workers use CPUs 8-19 and a 6 GiB per-process virtual memory limit. Generation has a 7200-second timeout. Guest loads have 16 GiB and one concurrent checker process per guest, across two Sparks. Transfer manifests and result identities record source, checker, executable and kernel hashes. Each guest writes a fresh output directory. Task scripts and durable process metadata are retained here.

Worktree: {'removed after generation and packaging' if (R/'worktree-removed.txt').exists() else '/var/tmp/kprog-worktrees/kprog-aframe161; automatically dropped after generation and packaging, within its TTL'}. Background PIDs at launch: {pids}. Expected generation end: {(datetime.datetime.fromisoformat(b['time'])+datetime.timedelta(hours=2)).isoformat()}; lifecycle guard deadline {(datetime.datetime.fromisoformat(b['time'])+datetime.timedelta(minutes=130)).isoformat()}. Spark load duration depends on the changed programs. Generation and checker logs stay on the PVC or Spark and transfer back on completion.

Exact next step: {'Read programs.tsv and vlog summaries; assign remaining refused requests by their recorded instruction evidence. Busy claims stay with their owning tasks; generation-incomplete entries need continuation from generate.log.' if complete else 'Collect this launched sweep: inspect generate.rc, driver.log, records.json, jobs.json and results/ under the raw directory. The background driver compares each generated B, dispatches reserved first loads, indexes returned verdicts, drops the task worktree, rewrites this receipt and commits it. If interrupted, resume collection without regenerating completed requests or reloading any retained B.'}

Blockers: {'none recorded in this snapshot' if not (R/'pipeline-error.txt').exists() else (R/'pipeline-error.txt').read_text()}.
'''
(D/'README.md').write_text(text);(D/'result.md').write_text(text);C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe161');C.mkdir(parents=True,exist_ok=True);(C/'result.md').write_text(text)
print('snapshot',len(before),len(after),len(rows),'cohort',dict(counts),'actual loads',len(actual),flush=True)
if '--commit' in sys.argv:
 msg=R/'receipt-message.txt';msg.write_text('Record arm64 landed-source sweep verdicts\n' if complete else 'Record arm64 landed-source sweep launch\n')
 args=['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','aframe161',str(msg),*[str(p.relative_to('/workspaces/repository')) for p in sorted(D.iterdir()) if p.is_file()]]
 with (R/('final-commit.log' if complete else 'launch-commit.log')).open('w') as f:p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 p.check_returncode()
 print('receipt committed; see commit log',flush=True)
