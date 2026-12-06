from pathlib import Path
import json,csv,collections,datetime,subprocess,sys
R=Path('/workspaces/kprog-raw/aframe180');D=Path('/workspaces/repository/kprog/results/verify-tasks/aframe180');D.mkdir(parents=True,exist_ok=True)
b=json.loads((R/'before.json').read_text());rec=json.loads((R/'records.json').read_text());jobs=json.loads((R/'jobs.json').read_text());rows={k:v.split('\t') for k,v in b['requests'].items()};before=set(b['retained_acceptances']);after=before|{k for k,v in rec.items() if v['status']=='accepted'};source=(R/'source-commit.txt').read_text().strip();verify=(R/'verify-commit.txt').read_text().strip();complete=(R/'driver.done').exists();counts=collections.Counter(x['status'] for x in rec.values());counts['pending-generation']=len(b['selected'])-len(rec);actual=[x for x in rec.values() if x.get('mode')=='one-changed-B-load']
with (D/'counts.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['application','before_accepted','after_accepted','total'])
 for app in sorted({v[1] for v in rows.values()}):
  keys={k for k,v in rows.items() if v[1]==app};w.writerow([app,len(keys&before),len(keys&after),len(keys)])
 w.writerow(['all',len(before),len(after),len(rows)])
with (D/'programs.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['request','application','source_commit','status','comparison','mode','B','previous_B','log'])
 for k in b['selected']:
  x=rec.get(k,{});w.writerow([k,rows[k][1],source,x.get('status','pending-generation'),x.get('comparison',''),x.get('mode',''),x.get('B',''),x.get('previous_B',b['previous'][k]['object']),x.get('log','')])
for n in ('before.json','records.json','jobs.json','claims-at-selection.json','native-aliases.json','setup-check.json','archive-check.json','source-commit.txt','verify-commit.txt','generate.sh','driver.py','load.py','server.py','report.py','cleanup-guard.py','launch.py','generate.log','driver.log','generate.rc','worktree-removal.log','relay-status.json'):
 if (R/n).is_file():(D/n).write_bytes((R/n).read_bytes())
pids={p.stem:p.read_text().strip() for p in R.glob('*.pid')};(D/'processes.json').write_text(json.dumps(pids,indent=2)+'\n')
for job in jobs:
 if not job.get('collected'):continue
 out=R/'results'/job['phase'];dest=D/'loads'/job['phase'];dest.mkdir(parents=True,exist_ok=True)
 for p in out.iterdir():
  if p.is_file() and (p.name.endswith(('.json','.log.gz','.vlog.txt'))):(dest/p.name).write_bytes(p.read_bytes())
now=datetime.datetime.now(datetime.timezone.utc).isoformat();deadline=(datetime.datetime.fromtimestamp((R/'generate.pid').stat().st_mtime,datetime.timezone.utc)+datetime.timedelta(minutes=110)).isoformat()
nextstep=('Read programs.tsv and each returned vlog summary; assign remaining refusals by their first instruction evidence. Do not reload equivalent B. Resolve post-xKDiTz with the reservation owner agenerr12 before scheduling it.' if complete else 'Collect the already launched sweep from /workspaces/kprog-raw/aframe180: inspect generate.rc, driver.log, records.json, jobs.json and results/. The driver compares each B, packages only reserved first loads, validates returned identities, adds verdicts, drops the task worktree and commits the completed receipt. If interrupted, resume existing jobs and claims; never regenerate completed requests or reload retained B.')
error=(R/'pipeline-error.txt').read_text() if (R/'pipeline-error.txt').exists() else 'No pipeline error recorded. post-xKDiTz is excluded under the existing agenerr12 reservation.'
summaries=[Path(x['log']).with_name(x['request']+'.vlog.txt').read_text().strip() for x in actual]
text=f'''Arm64 refused-request refresh aframe180

Snapshot {now}. Generation source and verification-tool source are pinned to landed master {source} (verification source {verify}). Production changes: none. The cohort contains {len(b['selected'])} Tracee requests whose latest indexed verdict is refused and which have no retained acceptance. Tetragon is excluded. post-xKDiTz is excluded under reservation owner agenerr12. The retained census combines aframe161's accepted set and indexed/task acceptances, carrying aframe177's 261/349 baseline. Accepted requests have zero generation or load in this task.

Before accepted / manifest total: {len(before)}/{len(rows)}; after this snapshot: {len(after)}/{len(rows)}. States: {dict(counts)}. Actual returned checker loads: {len(actual)}. counts.tsv gives every application before and after. Each verdict stays with its B and source commit. bsame.py compares executable contents with the latest retained object; if a retained object has been removed, its indexed canonical digest is compared with bsame.py --digest. Same B keeps its verdict before claim. Different B uses vindex claim: 0 retained, 1 reserved for first load, 3 busy. No repeated checker loads are scheduled.

Two generation workers use CPUs 8-19. The 6 GiB address-space bound applies only to generation processes. The generation group has a 110-minute lifecycle limit, expected no later than {deadline}; workload completion may be earlier. Each changed B is loaded once in a fresh 16 GiB arm64 KVM guest on a Spark, outside that bound, with one checker process per guest. All logs and evidence remain on the PVC or on Spark for transfer. Identity manifests bind the B, metadata, map shapes, verification launcher, checker binary and kernel. vlog.py summaries are retained beside each returned checker log.

Worktree: {'removed after generation and packaging' if (R/'worktree-removed.txt').exists() else '/var/tmp/kprog-worktrees/kprog-aframe180; automatically removed after generation and packaging or by the 130-minute guard'}. Background PIDs: {pids}. Spark launch and PID output: coordinator/spark-relay/res/aframe180-001.out and aframe180-002.out. Expected output: {R}/gen/*/gen.json, generate.rc, jobs.json, aframe180-*-result.tar.gz, records.json and driver.done. Check the job's phase on Spark under /home/yunwei37/kprog-verify/aframe180. This receipt is a {'completed' if complete else 'pending'} verification snapshot.

Returned checker summaries: {summaries}

Exact next step: {nextstep}

Blockers: {error}
'''
(D/'README.md').write_text(text);(D/'result.md').write_text(text);(R/'result.md').write_text(text);C=Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe180');C.mkdir(parents=True,exist_ok=True);(C/'result.md').write_text(text)
print('snapshot',len(before),len(after),len(rows),'states',dict(counts),'returned loads',len(actual),flush=True)
if '--commit' in sys.argv:
 msg=R/'receipt-message.txt';msg.write_text('Record arm64 refused-request refresh verdicts\n' if complete else 'Record arm64 first refusal and lifecycle handoff\n');paths=[str(p.relative_to('/workspaces/repository')) for p in sorted(D.rglob('*')) if p.is_file()]
 with (R/('final-commit.log' if complete else 'launch-commit.log')).open('w') as f:p=subprocess.run(['bash','/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh','aframe180',str(msg),*paths],stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
 p.check_returncode();print('receipt committed; see commit log',flush=True)
