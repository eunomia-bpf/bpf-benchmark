from pathlib import Path
import datetime,json,subprocess,shutil,hashlib,csv
r=Path('/workspaces/kprog-raw/xhelpertet');repo=Path('/workspaces/repository');w=Path('/var/tmp/kprog-worktrees/kprog-xhelpertet');d=repo/'kprog/results/verify-tasks/xhelpertet';d.mkdir(parents=True,exist_ok=True)
now=datetime.datetime.now(datetime.timezone.utc).isoformat();diagnosis=json.loads((r/'diagnosis.json').read_text())
results={}
p=r/'pilot-result.json'
if p.exists():results['post-A3LRBC']=json.loads(p.read_text())
for p in (r/'remaining-results').glob('post-*.json'):
 if not p.name.endswith('-context.json'):results[p.stem]=json.loads(p.read_text())
head=subprocess.check_output(['git','-C',str(w),'rev-parse','HEAD'],text=True).strip()
rows=[]
for x in diagnosis:
 post=x['request'];v=results.get(post,{});candidate=r/'candidate-gen'/('x86_kvm_corpus_20261201_164031_677736-'+post)
 rows.append({'request':post,'app':'Tetragon','retained_status':x['retained_verdict'],'retained_B':x['B'],'retained_log':x['log'],'candidate_commit':head,'candidate_status':v.get('status','pending'),'candidate_B':str(candidate/'trusted_x86.bpf.o') if (candidate/'trusted_x86.bpf.o').exists() else '', 'candidate_log':v.get('log',''),'result':str(r/'pilot-result.json' if post=='post-A3LRBC' else r/'remaining-results'/(post+'.json'))})
with (d/'programs.tsv').open('w') as f:
 z=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');z.writeheader();z.writerows(rows)
accepted=sum(x['candidate_status']=='accepted' for x in rows);pending=sum(x['candidate_status'] not in ('accepted','refused') for x in rows)
(d/'application-counts.tsv').write_text('application\tcohort\tbefore_accepted\tbefore_refused\tafter_retained_accepted\tafter_retained_refused\tcandidate_accepted\tcandidate_refused\tcandidate_pending\n'+f'Tetragon\t10\t0\t10\t0\t10\t{accepted}\t{sum(x["candidate_status"]=="refused" for x in rows)}\t{pending}\n')
for n in ['diagnosis.json','source-identities.json','input-groups.json','requests.tsv','retained-guard-evidence.txt','base-generation-stop.json','latest-retained.json','self-review.json']:
 shutil.copyfile(r/n,d/n)
for n in ['candidate-generate.sh','remaining-generate.sh','verify-after.py','verify-remaining.py','snapshot-receipt.py']:
 shutil.copyfile(r/n,d/n)
for n in ['read-src-check.log','stack-read-check.log','base-stack-read-check.log']:
 shutil.copyfile(r/n,d/n)
(d/'candidate-results.json').write_text(json.dumps(results,indent=2)+'\n')
jobs=[]
for pid,role in [(3837406,'pilot generation'),(3842786,'pilot comparison and first-load watcher'),(3856744,'remaining generation: two workers'),(3857654,'remaining comparison and first-load watcher')]:
 p=Path('/proc')/str(pid)
 if p.exists():jobs.append({'pid':pid,'role':role,'command':(p/'cmdline').read_bytes().replace(b'\x00',b' ').decode(errors='replace')})
(d/'active-jobs.json').write_text(json.dumps({'snapshot_utc':now,'jobs':jobs,'expected_finish_utc':'2026-12-04T10:00:00Z to 2026-12-04T10:50:00Z (estimate; depends on generation stages)','worktree_reaper_deadline_utc':'2026-12-04T10:55:00Z'},indent=2)+'\n')
verification={n:hashlib.sha256((w/n).read_bytes()).hexdigest() for n in ('kprog/verify/run_guest.sh','kprog/verify/verify_guest.py')}
(d/'candidate-source.json').write_text(json.dumps({'generation_commit':head,'verification_commit':head,'verification_sha256':verification,'production_delta':{'kprog/x86/x86_sim_local_bpf.h':'+1/-1','kprog/docs/freeze-open.tsv':'+1'},'landed':False,'snapshot_utc':now},indent=2)+'\n')
(d/'README.md').write_text('''Tetragon aliased-stack helper condition

The ten requests in programs.tsv have retained refused verdicts. diagnosis.json records each source call site, generated argument types, and the stock checker condition. P passes false to the sleepability guard; the retained B reads an unconstrained byte at that guard and reaches the same sleepable helper. The checker declines the reachable helper in program type 2.

Candidate 3f64313f27 indexes saved aliased stack reads in logical stack coordinates, matching stores. The physical memory read, bytes, helper identity, source P and stock checker stay unchanged. The design sentence is: the faithful interpreter is specialized to P and the stock checker performs its ordinary analysis.

Raw products and load logs remain at /workspaces/kprog-raw/xhelpertet/. programs.tsv identifies per-request products and verdicts. A candidate receives bsame comparison, shared-index claim, at most one load, and index add. Identical B and indexed verdicts reuse their retained outcomes.

The existing memory-read source check reported 338000 cases. The existing stack-read check reported the same null-pointer runtime error at c/X86Pointer.c:188 on baseline and candidate. No new unit test was added.

application-counts.tsv distinguishes retained counts from pending candidate work. Candidate acceptance counts enter the application census after landing.
''')
text=f'''Snapshot: {now}
Candidate source: {head}; worktree /var/tmp/kprog-worktrees/kprog-xhelpertet.
Retained Tetragon counts: 0 accepted / 10 refused. Candidate: {accepted} accepted / {sum(x['candidate_status']=='refused' for x in rows)} refused / {pending} pending.
Production candidate is committed and has not landed. The task retains all earlier verdicts.

Next step:
1. Read /workspaces/kprog-raw/xhelpertet/pilot-result.json and remaining-results/post-*.json, plus candidate-gen/*/gen.json. Read active-jobs.json before starting processes; the existing watchers perform comparison, claim, first load and add. Do not start a second watcher or load an already claimed B.
2. For a new refusal summarize its log with coordinator/tools/vlog.py, then inspect only its instruction excerpt. Continue the logical-stack-coordinate fix from kprog/x86/x86_sim_local_bpf.h:1509 and kprog/verifier_range_shaping.h:104. Retained source/helper evidence is in diagnosis.json.
3. When named requests gain and no named acceptance is lost, land with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land xhelpertet. Otherwise retain the verdicts and drop with wt.sh drop xhelpertet, or continue before the worktree deadline. Never regenerate accepted requests.
4. Before landing or dropping, run snapshot-receipt.py again while the worktree exists. After land/drop, update the recorded outcome and source hash, then commit only this receipt directory with coordinator/csub/commit.sh.

Active jobs: {', '.join(str(x['pid'])+' ('+x['role']+')' for x in jobs) or 'none'}.
Expected remaining completion: 2026-12-04 10:00-10:50 UTC (estimate). Worktree reaper deadline: 10:55 UTC; coordinate landing or preservation before then.
Blocker: candidate generation and first verdicts are pending. Existing stack-read host check reports the baseline null-pointer error as well.
'''
(d/'result.md').write_text(text)
Path('/workspaces/.agent-state/kprog-lanes/coordinator/cx/xhelpertet2/result.md').write_text(text)
print(json.dumps({'candidate_accepted':accepted,'pending':pending,'jobs':[x['pid'] for x in jobs],'receipt':str(d)}))
