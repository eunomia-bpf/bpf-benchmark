from pathlib import Path
import csv,collections,datetime,gzip,hashlib,json,runpy,shutil,subprocess
R=Path('/workspaces/kprog-raw/xcensus22'); A=Path('/workspaces/kprog-raw/xcensus24'); T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools'); M=Path('/workspaces/repository'); D=R/'receipt'; P=M/'kprog/results/verify-census-x86/20261204T173059Z-refresh3'
K='x86_kvm_corpus_20261201_143829_608812-post-iHEGcn'; d=json.loads((R/'decisions'/(K+'.json')).read_text()); g=json.loads(Path(d['gen_json']).read_text()); identity=json.loads((R/'verification-identity.json').read_text())
def call(*args):
 p=subprocess.run(list(args),stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);return p.stdout.strip()
lookup=json.loads(call('python3',str(T/'vindex.py'),'lookup',d['object'],d['context']))
assert lookup['match'] and lookup['matching_loads']==1 and lookup['verdict']==d['status']=='refused'
assert lookup['log']==d['verifier_log'] and Path(lookup['log']).is_file()
assert g['source_commit']==g['source_commit_end']==identity['commit']=='097e76006ed21e10c3b76f78ca92cbb52e37eb9d'
assert not g['source_diff'] and not g['source_diff_end']
same=call('python3',str(T/'bsame.py'),lookup['object'],d['object']);assert same.startswith('same')
previous=call('python3',str(T/'bsame.py'),d['latest_retained']['object'],d['object']);assert previous.startswith('different:')
vlog=call('python3',str(T/'vlog.py'),d['verifier_log']).split('\t');assert vlog[1]=='refused'
loader=json.loads(Path(d['loader_json']).read_text());assert loader['status']=='refused'
ops=[json.loads(l) for l in (R/'vindex-operations.jsonl').read_text().splitlines() if K in l];assert len([o for o in ops if o['op']=='add' and o['rc']==0])==1
attempts=[json.loads(l) for l in (R/'load-attempts.jsonl').read_text().splitlines()];assert len(attempts)==len({x['key'] for x in attempts})==38
assert sum(x['key']==K for x in attempts)==1
published=list(csv.DictReader((P/'cohort.tsv').open(),delimiter='\t'));assert len(published)==79
active=[]
for line in call('ps','-eo','pid,args').splitlines()[1:]:
 pid,args=line.strip().split(None,1)
 if any(s in args for s in ['/xcensus22/generate.sh','/xcensus22/controller.sh','kprog-xcensus22/kprog/trusted_service.py','kprog/verify/gen.py /workspaces/kprog-raw/xcensus22/']):active.append(dict(pid=pid,command=args))
assert not active,active
recon=dict(task='xcensus24',snapshot=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=g['source_commit'],verify_commit=identity['commit'],published_before=dict(collections.Counter(x['status'] for x in published)),request=d['post'],generation_already_completed=True,generation_end=(R/'generation-end.txt').read_text().strip(),generation_rc=int((R/'generation.rc').read_text()),previous_B_comparison=previous,indexed_B_comparison=same,index={k:lookup[k] for k in ['key','match','matching_loads','verdict','object','log','time','task']},first_refusal=vlog[3],B_index=vlog[2],processed=vlog[4],load_attempts_before=38,new_generations=0,new_loads=0,active_prior_jobs=active,worktree_created=False,worktree_reason='Generation and its indexed first verdict completed before the restart; closure uses retained persistent records.')
assert recon['generation_rc']==0
(A/'reconciliation.json').write_text(json.dumps(recon,indent=2)+'\n')
runpy.run_path(str(R/'report.py'))
s=json.loads((D/'summary.json').read_text());assert s['pending']==0 and s['cohort']==79 and s['accepted']==296 and s['generation_records']==73 and s['completed_representatives']==45 and s['first_load_attempts']==38
assert s['decisions']==dict(refused=69,accepted=10)
s.update(closure_done=True,closure_task='xcensus24',closure_basis='All 79 request verdicts reconciled with retained generation and indexed load records.',prior_controller_end_recorded=False,expected_finish=None,estimate_basis='Completed; no generation or load remains.',new_generations_this_session=0,new_loads_this_session=0)
(D/'summary.json').write_text(json.dumps(s,indent=2)+'\n')
lines=['X86 census refresh 3: completed.','',f'Snapshot {s["snapshot"]}. Generation and verification source: {s["source_commit"]}.','All 79 cohort requests have verdicts: 10 accepted and 69 refused. All 385 application requests have retained observations; 296 are accepted.','Previous census accepted 286/385; retained landed gains 6; refresh gains 4. Generation completed for 73 request associations in 45 exact-input groups. First-load attempts: 38, with unique request keys.','','Accepted/total before -> after:']
lines += [f'- {c["app"]}: {c["before_accepted"]}/{c["total"]} -> {c["accepted"]}/{c["total"]}.' for c in s['counts']]
lines += ['','post-iHEGcn completed generation at 2026-12-04T19:48:09Z before the restart. Its B at 097e76006e received one indexed refusal at 2026-12-04T19:48:17.897032+00:00: B366, invalid write to stack R10 off=-536 size=8; processed=328. The prior and current B differ; the current B matches the indexed B. Closure reused this verdict with zero regeneration and zero loads.','The prior receipt snapshot at 19:39Z preceded this completed verdict. reconciliation.json binds the completion to its B, context, index entry and raw checker log. Raw generation, comparison, claim, add and load records remain under /workspaces/kprog-raw/xcensus22/.','', 'Production changes: zero. Existing acceptances remain retained. No timing run occurred. verdicts.tsv covers all 385 requests; cohort.tsv and decided.tsv cover all 79 cohort requests; pending.tsv contains its header only. remaining-groups.tsv records the 89 remaining refusals by application and first refusal.','Retained candidate-to-master source mappings: copyhelper round15 maps 5b5e1ac7e0 to d330300223; round16 maps 95dcd158c5 to 29f87edfb9. The indexed post-XPJ8Pg acceptance uses ancestor cf4b3148cb. Source evidence and logs are named per request.','','Runtime: no generation or load remains active for this census. No worktree was needed for this receipt reconciliation. The xcensus22 worktree is absent; git worktree prune removes any stale administrative entry. Historical PID files copied with the receipt describe the earlier run. The controller-end marker was absent; completion is established from the 79 decisions and retained index records.','','Exact next step: dispatch an individual compiler task for a remaining group in remaining-groups.tsv. For post-iHEGcn, start from its cohort.tsv row, source commit 097e76006e, the B and verifier_log paths in reconciliation.json, and kprog/x86/packet_bounds_ir.cpp. Its existing B retains its recorded refusal.','Blockers to this census closeout: none.']
(D/'result.md').write_text('\n'.join(lines)+'\n')
shutil.copyfile(A/'reconciliation.json',D/'reconciliation.json');shutil.copyfile(A/'closeout.py',D/'closeout.py')
# Durable evidence for the newly published final request, alongside raw retained paths.
E=D/'final-request';E.mkdir(exist_ok=True)
for src,name in [(Path(d['gen_json']),'gen.json'),(Path(d['context']),'context.json'),(Path(d['loader_json']),'verdict.json'),(Path(d['verifier_log']),'checker.log.gz')]:shutil.copyfile(src,E/name)
(E/'decision.json').write_text(json.dumps(d,indent=2)+'\n');(E/'index-operations.jsonl').write_text(''.join(json.dumps(o)+'\n' for o in ops))
for src in D.iterdir():
 if src.is_file():shutil.copyfile(src,P/src.name)
shutil.copytree(E,P/'final-request',dirs_exist_ok=True)
(A/'result.md').write_text((D/'result.md').read_text());print(json.dumps(dict(published=79,accepted=296,refused=89,new_loads=0,pending=0)))
