from pathlib import Path
import csv,json,gzip,shutil,collections,hashlib,datetime,subprocess
ROOT=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/census25');D=ROOT/'kprog/results/verify-tasks/census25'
def read(n):return list(csv.DictReader((D/n).open(),delimiter='\t'))
def table(n,rs,fields=None):
 fields=fields or list(rs[0]);f=(D/n).open('w');w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(rs);f.close()
rows=read('x86.tsv')+read('arm64.tsv');closed={'xdivscalar2':['post-PuYq2a','post-a8QccF','post-e5xyPj','post-jh6Quu','post-m1VTfF','post-Odott1'],'xunbound':['post-zoQSF2'],'xscalarmem16':['post-2kO4j3','post-JnbpzZ']}
for r in rows:
 for task,posts in closed.items():
  if r['arch']=='x86' and r['request'] in posts:r.update(owner=task,ownership='closed-inquiry',ownership_evidence='kprog/results/verify-tasks/'+task+'/result.md',receipt='kprog/results/verify-tasks/'+task)
 if r['request'] in ['post-Kz5ys3','post-v5OkZx','post-Xpuai5','post-l4q9XW']:
  r.update(owner='pside36',ownership_evidence='kprog/results/verify-tasks/pside36/evidence.json; retained acceptance and later B refusal coexist',receipt='kprog/results/verify-tasks/pside36')
 if not r['receipt']:r['receipt']=r['baseline_receipt'] if r['status']=='accepted' else r['ownership_evidence']
 r['index_association']='indexed retained identity' if r['index_key'] else 'retained census acceptance; accepted B/index association unavailable'
 r['requested_B_object']=r['B_object']
 assert r['ownership']!='closed-inquiry' or r['receipt']
# Exact primary cohorts supersede incidental references to neighboring task requests.
active=json.loads((D/'snapshot.json').read_text())['active_tasks']
for r in rows:
 fam=None
 if r['arch']=='x86' and r['request']=='post-g3rXmG':fam='xlimit'
 if r['arch']=='x86' and r['request']=='post-LSEu4v':fam='xlsframe'
 if r['arch']=='arm64' and r['request'] in ['post-BYpc61','post-JKA8lH','post-xKDiTz']:fam='agenerr'
 cohort=list(csv.DictReader((ROOT/'kprog/results/verify-tasks/copyhelper/round44/programs.tsv').open(),delimiter='	'))
 if any(c['arch']==r['arch'] and c['post']==r['request'] for c in cohort):fam='copyhelper'
 if fam and r['status']=='refused':
  task=active[fam];prompt='/workspaces/.agent-state/kprog-lanes/coordinator/cx/'+task+'/prompt.md'
  r.update(owner=task,ownership='running',ownership_evidence=prompt+('; kprog/results/verify-tasks/copyhelper/round44/programs.tsv' if fam=='copyhelper' else '; exact named request'),receipt=prompt)

# Keep actual requested B paths for published equivalent-identity aliases.
alias=json.loads((R/'alias-lookups.json').read_text())
for r in rows:
 a=alias.get(r['arch']+':'+r['request'])
 if a:r['requested_B_object']=a['receipt']['B']
for a in ['x86','arm64']:table(a+'.tsv',[r for r in rows if r['arch']==a])
counts=[];groups=[];unc=[]
for a in ['x86','arm64']:
 for app in sorted({r['application'] for r in rows if r['arch']==a}):
  rs=[r for r in rows if r['arch']==a and r['application']==app];counts.append(dict(arch=a,application=app,total=len(rs),prior_census_accepted=sum(r['baseline_status']=='accepted' for r in rs),before_accepted=sum(r['status']=='accepted' for r in rs),after_accepted=sum(r['status']=='accepted' for r in rs),refused=sum(r['status']=='refused' for r in rs),running=sum(r['status']=='refused' and r['ownership']=='running' for r in rs),closed_inquiry=sum(r['status']=='refused' and r['ownership']=='closed-inquiry' for r in rs),uncovered=sum(r['ownership']=='uncovered' for r in rs)))
 for cl in sorted({r['first_refusal_class'] for r in rows if r['arch']==a and r['status']=='refused'}):
  rs=[r for r in rows if r['arch']==a and r['first_refusal_class']==cl];us=[r for r in rs if r['ownership']=='uncovered'];groups.append(dict(arch=a,first_refusal_class=cl,count=len(rs),running=sum(r['ownership']=='running' for r in rs),closed_inquiry=sum(r['ownership']=='closed-inquiry' for r in rs),uncovered=len(us),requests=','.join(r['request'] for r in rs)))
  if us:unc.append(dict(arch=a,first_refusal_class=cl,count=len(us),representative=us[0]['request'],B_index=us[0]['B_index'],first_refusal=us[0]['first_refusal'],B_object=us[0]['B_object'],verifier_log=us[0]['verifier_log'],requests=','.join(r['request'] for r in us)))
table('application-counts.tsv',counts);table('refusal-groups.tsv',groups);table('uncovered.tsv',unc)
assert len(rows)==710 and sum(r['status']=='accepted' for r in rows)==541
assert [sum(c['after_accepted'] for c in counts if c['arch']==a) for a in ['x86','arm64']]==[298,243]
assert sum(r['ownership']=='uncovered' for r in rows)==14
assert all(r['index_key'] and r['B_index'].startswith('B') and r['first_refusal'] for r in rows if r['status']=='refused')
assert len({(r['arch'],r['request']) for r in rows})==710
for name in ['index-snapshot.tsv','lookups.json','alias-lookups.json','prompts.json','vlog-summary.tsv']:
 with (R/name).open('rb') as src,gzip.open(D/(name+'.gz'),'wb') as dst:shutil.copyfileobj(src,dst)
shutil.copyfile(R/'build-fixed.py',D/'build.py')
snap=json.loads((D/'snapshot.json').read_text());snap.update(counts=counts,completed=datetime.datetime.now(datetime.timezone.utc).isoformat(),lookup_method='vindex.identity using retained B digest and context, vindex.retained on pinned shared index; vindex.lookup for three published aliases',index_unassociated_acceptances=sum(not r['index_key'] for r in rows),read_only=True,claims=0,adds=0,background_jobs=[]);(D/'snapshot.json').write_text(json.dumps(snap,indent=2)+'\n')
lines=['Completed the two-architecture retained-verdict ownership census.','',f"Snapshot {snap['snapshot']}, master {snap['master']}. No generation, loads, claims, production edits or background jobs. Retained acceptance totals at entry and exit: x86 298/385; arm64 243/325.",'','Application accepted/total before -> after:']
for c in counts:lines.append(f"- {c['arch']} {c['application']}: {c['before_accepted']}/{c['total']} -> {c['after_accepted']}/{c['total']} (prior census {c['prior_census_accepted']}/{c['total']}).")
lines+=['','The prior published census tables contain x86 296 and arm64 221 acceptances. Existing task observations add two and twenty-two retained acceptances respectively. post-zL9Ezm reuses the copyhelper43 B/context identity of post-3almT5; alias-lookups.json.gz preserves the object/context lookup. These are reconciled earlier results, with zero new measurements.','','Refusal ownership: x86 87 = 53 running + 34 closing inquiries + 0 uncovered. arm64 82 = 46 running + 22 closing inquiries + 14 uncovered. refusal-groups.tsv contains every class and request. xrange14, xdivscalar2, xunbound and xscalarmem16 provide additional closing source-contract receipts. The four pside36 requests retain their earlier acceptances alongside the later B refusals and unresolved proof obligations.','','Exact next step: assign one compiler task to each uncovered request in uncovered.tsv. The thirteen processed-instruction-limit requests are post-B0KoCB, post-BaOvv0, post-HjFXMH, post-LZV15h, post-TnsNgx, post-X3m69G, post-dO0ERA, post-djjiwy, post-jJaGUV, post-pG39bL, post-pweIsT, post-r9Lp3W and post-zxoS6w. Start with representative post-B0KoCB at B57660, its B_object and verifier_log in uncovered.tsv, and kprog/verifier_shaping.py plus kprog/arm64/micro-prog/generate_micro_sim_proofs.py. The frame request is post-bdmdyi at B20925, stack write offset -536; start with its retained B/log in uncovered.tsv and the same generator. Read the current source and existing task ownership before implementation.','','Table scope: status selects a retained acceptance when one exists; otherwise it selects the most recent indexed refusal. Each refusal class and B index comes from vlog.py on that indexed log. Indexed candidates keep their own B/source identity; the tables do not assert that a refusing candidate was landed. Accepted census observations without a matched accepted index row remain accepted and explicitly carry an unavailable-association label (70 requests). Their baseline receipt is the evidence, and the index contains other versions of those requests. No new B is produced to fill that metadata gap.','','index-snapshot.tsv.gz pins the index; lookups.json.gz, alias-lookups.json.gz, prompts.json.gz and vlog-summary.tsv.gz retain the lookup and ownership inputs. build.py and finalize.py describe the collection and reconciliation. Snapshot receipt files record the source paths; no running workflow was paused. Blockers to this named step: none. No PIDs or finish estimate apply.']
assert snap['index_unassociated_acceptances']==70
(D/'result.md').write_text('\n'.join(lines)+'\n')
(D/'README.md').write_text('x86.tsv and arm64.tsv cover all 710 requests. application-counts.tsv records prior-census and task-entry/task-exit totals. refusal-groups.tsv groups retained refusals; uncovered.tsv is the next-task list. result.md defines verdict selection, snapshot boundaries and evidence limits. All indexed refusal logs are preserved at their named paths.\n')
validation=dict(rows=710,x86=385,arm64=325,accepted=541,refused=169,uncovered=14,all_refusals_indexed=True,unique_requests=True,new_generations=0,new_loads=0);(D/'validation.json').write_text(json.dumps(validation,indent=2)+'\n');shutil.copyfile(Path(__file__),D/'finalize.py');print(json.dumps(validation))
