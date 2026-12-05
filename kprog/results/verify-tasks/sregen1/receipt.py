from pathlib import Path
import csv,json,collections,subprocess,datetime,shutil,hashlib,gzip
R=Path('/workspaces/kprog-raw/sregen1');D=Path('/workspaces/repository/kprog/results/verify-tasks/sregen1');D.mkdir(parents=True,exist_ok=True)
S=json.loads((R/'selection.json').read_text());rec=json.loads((R/'records.json').read_text());now=datetime.datetime.now(datetime.timezone.utc).isoformat()
def table(name,rows,fields):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(rows)
rows=[]
for x in rec.values():
 summary=x.get('log_summary','').split('\t');prior=next(r for r in S['selection'] if r['request_context']==x['key'])
 rows.append(dict(arch=x['arch'],request=x['request'],request_context=x['key'],application=x['application'],classification=x['classification'],source_commit=x['source_commit'],B=x['B'],B_digest=x.get('B_digest','pending-generation'),status=x['status'],mode=x.get('mode',''),rounded_chain_upper_bound=x.get('frames',{}).get('rounded_chain_upper_bound',''),comparison=x.get('comparison',''),verifier_log=x.get('log',''),first_refusal=summary[3] if len(summary)>3 else '',B_index=summary[2] if len(summary)>2 else '',processed=summary[4] if len(summary)>4 else '',previous_B=x['previous_B'],previous_B_digest=x['previous_B_digest'],previous_verdict=x['previous_verdict'],previous_log=x['previous_log'],census_first_refusal=prior['first_refusal'],census_B_index=prior['B_index']))
table('programs.tsv',rows,list(rows[0]))
table('excluded.tsv',S['excluded'],['arch','request','owner','reason'])
counts=[]
for a,app in sorted({(r['arch'],r['application']) for r in S['baseline']}):
 b={r['status']:r['count'] for r in S['baseline'] if r['arch']==a and r['application']==app}
 named=[x for x in rec.values() if x['arch']==a and x['application']==app];gain=sum(x['status']=='accepted' for x in named)
 counts.append(dict(arch=a,application=app,before_retained_accepted=b.get('accepted',0),before_retained_refused=b.get('refused',0),after_retained_accepted=b.get('accepted',0)+gain,after_retained_refused=b.get('refused',0)-gain,named_requests=len(named),current_B_recorded_verdict=sum(x['status'] in ('accepted','refused') for x in named),pending_new_B=sum(x['status'] not in ('accepted','refused') for x in named)))
table('application-counts.tsv',counts,list(counts[0]))
jobs=[]
for name in ('generation','x86-generation','arm64-generation','post-generation','x86-load','x86-guest'):
 p=R/(name+'.pid')
 if p.exists():
  pid=p.read_text().strip();v=subprocess.run(['ps','-p',pid,'-o','pid=,ppid=,stat=,etime=,comm='],capture_output=True,text=True)
  jobs.append(dict(job=name,pid=pid,state=v.stdout.strip() or 'finished',expected_finish_UTC='2026-12-05T16:00:00Z estimate from retained generation elapsed times' if 'generation' in name else 'finished' if not v.stdout.strip() else '2026-12-05T15:20:00Z estimate',output=str(R/('gen-x86 and gen-arm64' if name=='generation' else name+'.log'))))
(D/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
with gzip.open(D/'selection.json.gz','wt') as f: json.dump(S,f)
with gzip.open(D/'records.json.gz','wt') as f: json.dump(rec,f)
for name in ('prepare.py','generate.sh','scan.py','frames.py','load-x86.py','finish-generation.sh','receipt.py'):
 shutil.copyfile(R/name,D/name)
state=dict(collections.Counter(x['status'] for x in rec.values()));modes=dict(collections.Counter(x.get('mode','pending') for x in rec.values()))
hashes={a:hashlib.sha256(Path('/workspaces/kprog-raw',p,'bin/verify-b').read_bytes()).hexdigest() for a,p in [('x86','verify-separate-20261201'),('arm64','verify-arm64-20261202')]}
verify_hash=hashlib.sha256(Path('/var/tmp/kprog-worktrees/kprog-sregen1/kprog/verify/verify_guest.py').read_bytes()).hexdigest()
print('receipt',state,'modes',modes)
(D/'README.md').write_text(f"""# Current-source regeneration
Snapshot {now}. Generation source and verification-tool source: {S['source_commit']}. Production changes: zero. Named population: 34 x86 requests and 24 arm64 requests. Selection starts from census25 and the shared verdict index; five retained acceptances and ten requests owned by running tasks are listed in excluded.tsv.

Current states: {state}. Modes: {modes}. programs.tsv keeps current B identities separately from the earlier B and its verdict. Pending B has no new checker verdict. application-counts.tsv counts retained acceptances/refusals and separately names pending B. Six newly generated x86 B received one checker load each; one equivalent request reused the resulting indexed verdict. Identical B stops before a load, and an indexed match or an existing reservation stops the claim path.

Generation runs two x86 workers and one arm64 worker on CPUs 8-19. The 6 GB virtual-memory limit is set only in each generation subshell. The x86 guest runs outside that limit with three load workers. frames.py records a conservative sum of rounded per-function frames, including direct frame accesses and derived frame-address operands, before load selection. Six x86 loads finished; their logs remain on the PVC. Source, request metadata, retained B, generated B, contexts, generation logs and load output remain under their original paths.

Verification binary SHA256: {hashes}. verify_guest.py SHA256: {verify_hash}. The x86 load driver checked the worktree and shared verify_guest.py bytes for equality before starting the guest. Generation, comparison and receipt scripts are included for continuation. Performance runs: zero.
""")
(D/'result.md').write_text(f"""# Result and exact continuation
Snapshot {now}. Source commit {S['source_commit']}. Production commits: none. Current states: {state}. Application counts before/after remain those in application-counts.tsv; no new acceptance has been recorded.

Background work: generation supervisor 976810, x86 generation wrapper 976812, arm64 generation wrapper 976813, post-generation identity driver 982164. jobs.json records current process states and outputs. Generation and final comparison are estimated to finish by 2026-12-05T16:00:00Z from retained per-request generation elapsed times. x86 load driver 981147 and guest launcher 981191 finished; their per-request records are in /workspaces/kprog-raw/sregen1/x86-load-20261205T150912Z-records.json. The task worktree remains /var/tmp/kprog-worktrees/kprog-sregen1 while generation uses it.

Next step: read /workspaces/kprog-raw/sregen1/post-generation.exit, records.json and frames.log. If generation is active, retain its PIDs without starting it again. After generation finishes, run scan.py and frames.py once if post-generation comparison failed; otherwise consume its recorded B identities. On remaining changed x86 B with rounded chain <=512, run load-x86.py outside any generation ulimit; it stops on retained and busy claims, writes a fresh guest output directory, and indexes each actual verdict. For arm64 changed B, use the aregen/aregen2 Spark guest packaging and load path, starting from arm64-requests.tsv, gen-arm64/, contexts/, inner-arm64/ and rounded frames in records.json. Compare has already been performed for entries with a recorded comparison; claim immediately before each first load and add immediately after. The completed six x86 B and indexed aliases keep their verdicts without another load.

Refresh receipt.py after merging new load records. Keep earlier verdicts beside their original B. Once generation, comparison and guest loads are complete, drop the unchanged worktree with wt.sh drop sregen1 and commit the refreshed receipt with csub/commit.sh. No production landing applies.

Open work: remaining generation and first verdicts for changed B. programs.tsv names each request, class, generated identity or pending-generation state, retained previous B, census refusal, and next-load status. No source or checker change is requested.
""")
print('receipt files',len(list(D.iterdir())))
