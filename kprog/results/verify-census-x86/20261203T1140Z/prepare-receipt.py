from pathlib import Path
from collections import Counter,defaultdict
import csv,json,hashlib,sys,runpy,datetime,shutil
M=Path('/workspaces/repository'); R=Path('/workspaces/kprog-raw/xcensus10'); OUT=Path('/workspaces/kprog-raw/xcensus11/receipt'); OUT.mkdir(exist_ok=True)
def read(p): return list(csv.DictReader(open(p),delimiter='\t'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def table(name,rows,fields=None):
 with (OUT/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
comparisons={'20261202-baseline':{x['post']:x for x in read(M/'kprog/results/verify-baseline-20261202/verdicts.tsv')}}
for t in ('0600','0800'):
 comparisons['20261203T'+t+'Z']={x['post']:x for x in read(M/f'kprog/results/verify-census-x86/20261203T{t}Z/verdicts.tsv')}
decisions=[json.loads(l) for l in (R/'decisions.jsonl').read_text().splitlines()]; bykey={x['key']:x for x in decisions}
assert len(decisions)==len(bykey)==391
summary={a[0]:a[1:] for a in (l.split('\t') for l in Path('/workspaces/kprog-raw/xcensus11/vlog-summary.tsv').read_text().splitlines())}
sys.argv=['bsame','--digest']; canon=runpy.run_path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py')['canon']
source=(R/'source-commit.txt').read_text().strip(); utility=(R/'verify-commit.txt').read_text().strip()
rows=[];records={};equal=[];loadrecords=[]
for request in (R/'requests.tsv').read_text().splitlines():
 run,app,post,entry,*_=request.split('\t'); key=run+'-'+post; d=bykey[key]
 x=dict(run=run,app=app,post=post,entry=entry,status='',mode=d['mode'],source_commit='',source_commit_end='',source_diff='',gen_json='',B_sha256='',loaded_source_commit='',loaded_source_diff='',loaded_gen_json='',loaded_B_sha256='',verify_commit='',loader_json='',verifier_log='',rc='',B='',error='',processed='',stack='',canonical_sha256='')
 for label,b in comparisons.items():x[label]=b.get(post,{}).get('status','absent')
 if not entry:
  assert d['mode']=='without-P';x['status']='without-P';rows.append(x);continue
 gj=R/'gen'/key/'gen.json';g=json.loads(gj.read_text()); records[str(gj)]=g
 assert g['source_commit']==source==g['source_commit_end'] and not g['source_diff'] and not g['source_diff_end'],post
 x.update(gen_json=str(gj),source_commit=g['source_commit'],source_commit_end=g['source_commit_end'],source_diff=g['source_diff'])
 if g['status']=='error':
  assert d['mode']=='generation-error';x.update(status='generation-error',error=g.get('error_head') or g['error']);rows.append(x);continue
 obj=gj.parent/'trusted_x86.bpf.o';x['B_sha256']=sha(obj)
 if d['mode']=='byte-identical':
  loadedgj=Path(d['retained_gen_json']); loadedobj=loadedgj.parent/'trusted_x86.bpf.o'
  a=canon(obj)[0];b=canon(loadedobj)[0];assert a==b,post
  x['canonical_sha256']=a;equal.append(dict(post=post,current_gen_json=str(gj),loaded_gen_json=str(loadedgj),current_sha256=x['B_sha256'],loaded_sha256=sha(loadedobj),canonical_sha256=a))
 else:
  assert d['mode']=='new-load' and d['verify_commit']==d['verify_commit_end'],post
  loadedgj=gj;loadedobj=obj
 loadedg=json.loads(loadedgj.read_text()); records[str(loadedgj)]=loadedg
 assert sha(loadedobj)==d['B_sha256'],post
 verify=d.get('verify_commit','')
 if not verify:
  vp=loadedgj.parent.parent.parent/'verify-commit.txt'
  if vp.exists():verify=vp.read_text().strip()
  else:raise RuntimeError('missing verification utility identity '+post)
 v=json.loads(Path(d['loader_json']).read_text()); assert (v['key'],v['app'])==(key,app),post
 s=summary[d['verifier_log']];assert s[0]==v['status'],post
 x.update(status=v['status'],loaded_gen_json=str(loadedgj),loaded_source_commit=loadedg['source_commit'],loaded_source_diff=loadedg.get('source_diff',''),loaded_B_sha256=d['B_sha256'],verify_commit=verify,loader_json=d['loader_json'],verifier_log=d['verifier_log'],rc=v.get('rc',''),B=s[1],error=s[2],processed=s[3].removeprefix('processed='),stack=s[4].removeprefix('stack='))
 if x['status']=='load-error':x['error']=f"loader rc={x['rc']}; no checker verdict or refusal message"
 if x['status']=='refused':assert x['error'],post
 loadrecords.append(dict(post=post,loader_json=x['loader_json'],record=v))
 rows.append(x)
assert Counter(x['status'] for x in rows)==Counter(accepted=183,refused=202,**{'generation-error':1,'load-error':2,'without-P':3})
assert len(equal)==70
attempts=(R/'load-attempted.txt').read_text().splitlines();assert len(attempts)==len(set(attempts))==317
assert {x['key'] for x in decisions if x['mode']=='new-load'}==set(attempts)
table('verdicts.tsv',rows);table('equivalence.tsv',equal)
(OUT/'generation.jsonl').write_text(''.join(json.dumps(dict(gen_json=p,generation=g),sort_keys=True)+'\n' for p,g in sorted(records.items())))
(OUT/'loader-records.jsonl').write_text(''.join(json.dumps(v,sort_keys=True)+'\n' for v in loadrecords))
counts=[]
for app in sorted({x['app'] for x in rows}):
 subset=[x for x in rows if x['app']==app];c=dict(application=app,requests=len(subset))
 for label in comparisons:
  c[label+'_accepted']=sum(x[label]=='accepted' for x in subset);c[label+'_loaded']=sum(x[label] in ('accepted','refused') for x in subset)
 for status in ('accepted','refused','generation-error','load-error','without-P'):c[status]=sum(x['status']==status for x in subset)
 c['loaded']=c['accepted']+c['refused'];c['new_load_attempts']=sum(x['mode']=='new-load' for x in subset);c['retained_decisions']=sum(x['mode']=='byte-identical' for x in subset)
 assert c['requests']==sum(c[s] for s in ('accepted','refused','generation-error','load-error','without-P'))
 counts.append(c)
counts.append(dict(application='Total',**{k:sum(x[k] for x in counts) for k in counts[0] if k!='application'}));table('counts.tsv',counts)
trans=[]
for x in rows:
 for label in comparisons:
  if x[label]!=x['status']:trans.append(dict(comparison=label,app=x['app'],post=x['post'],before=x[label],after=x['status'],source_commit=x['source_commit'],loaded_source_commit=x['loaded_source_commit']))
table('transitions.tsv',trans)
groups=defaultdict(list)
for x in rows:
 if x['status'] in ('refused','generation-error','load-error'):groups[x['app'],x['status'],x['error']].append(x['post'])
lines=['# First refusal and error groups','','Every request is listed by its first checker message. Loader errors and generation errors retain their separate status.']
for (app,status,error),posts in sorted(groups.items()):
 lines.extend(['',f'## {app}: {status}; {len(posts)} requests','',error,'',', '.join(posts)])
(OUT/'groups.md').write_text('\n'.join(lines)+'\n')
lines=['# Census transitions','','All status changes are in transitions.tsv, including pending outcomes in the 0800Z snapshot.']
for label in comparisons:
 lines.extend(['',f'## {label}'])
 for before,after in (('refused','accepted'),('accepted','refused'),('accepted','load-error'),('accepted','generation-error')):
  items=[x for x in trans if x['comparison']==label and (x['before'],x['after'])==(before,after)]
  lines.extend(['',f'{before} to {after}: {len(items)}.'])
  for app in sorted({x['app'] for x in items}):lines.extend(['',app+': '+', '.join(x['post'] for x in items if x['app']==app)+'.'])
(OUT/'transitions.md').write_text('\n'.join(lines)+'\n')
for name in ('requests.tsv','decisions.jsonl','source-commit.txt','verify-commit.txt','compiler.sha256','verification.sha256','load-attempted.txt','generation.rc','loads.complete'):
 shutil.copyfile(R/name,OUT/name)
shutil.copyfile('/workspaces/kprog-raw/xcensus11/vlog-summary.tsv',OUT/'vlog-summary.tsv')
shutil.copyfile(__file__,OUT/'prepare-receipt.py')
(OUT/'provenance-audit.txt').write_text(f'391 unique decisions and requests; 388 generation records at {source}; 317 unique new load attempts; 387 loader identities and loaded object hashes; 70 retained object canonical equivalences; 385 checker verdicts; 2 loader errors. Current and actually loaded full-file hashes are recorded separately. Each retained utility identity resolves to its decision or retained run verify-commit.txt. No new loads were performed for this receipt.\n')
lines=['# Completed x86 per-program census receipt','',f'Generation source: `{source}`. New-load verification utility: `{utility}`. Raw run: `/workspaces/kprog-raw/xcensus10/`. The 391 decisions completed at 2026-12-03T11:40Z. This receipt was assembled at '+datetime.datetime.now(datetime.timezone.utc).isoformat()+'.','', '| Application | 12-02 accepted/loaded | 0600Z accepted/loaded | 0800Z accepted/loaded | Current accepted/loaded | Generation errors | Loader errors | Without P |','|---|---:|---:|---:|---:|---:|---:|---:|']
for c in counts:
 vals=[f"{c[label+'_accepted']}/{c[label+'_loaded']}" for label in comparisons]
 lines.append('| '+c['application']+' | '+' | '.join(vals)+f" | {c['accepted']}/{c['loaded']} | {c['generation-error']} | {c['load-error']} | {c['without-P']} |")
lines.extend(['','The 0800Z snapshot has 277 pending requests. Its completed outcomes are compared directly; pending outcomes remain pending in that snapshot. The current census has no pending decisions. There are 183 accepted and 202 refused checker verdicts, one generation error, two loader errors and three requests without P.','', 'There were 317 new load attempts and 70 retained decisions. Each retained object matches the regenerated object through bsame.py canonical comparison. equivalence.tsv records both full-file hashes and the common canonical hash. verdicts.tsv records the current source and the source of the object actually loaded, generation records, utility commit, loader JSON, first checker message, B index, processed instructions and stack. generation.jsonl and loader-records.jsonl preserve the records used.','', 'Both original BCC regressions, post-12BpXc and post-hrK7nx, were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. The existing bisection and all-25 BCC candidate batch are recorded in kprog/results/verify-tasks/xcensus6/README.md and points.jsonl. This census records both accepted with 6,822 processed instructions and stack 48; BCC has 24/25 accepted. No accepted-to-refused transition occurs against the 12-02 baseline, 0600Z census or 0800Z snapshot.','', 'The Katran/OTel regressions recorded at 0800Z were introduced by 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 and repaired by f1204c09b0413a27c1fa8d799b6cd8852dec0db9. The xregress2 receipt preserves that batch. transitions.md lists all accepted/refused transitions by application.','', 'post-JnVyYp: this generation attempt ended after 7200.1 seconds with `timeout 7200 s`, at the generation source above. Its gen.json records the timeout; no B or loader verdict was produced. The 0600Z attempt separately records llc-18 packed-MIR object emission exceeding the configured 4096-byte BPF stack limit. Both outcomes retain their source and run.','', 'post-MbcWYu and post-xphN8u: inherited xhelparg2 loader records have status load-error and rc=-9, with no checker verdict or processed-instruction summary. Their current B matches the retained B canonically. Their actual loaded source is 8057f7356d2db4a8a41edbfcddecb10fa30836e2; verification utility c6db3ef927932077af2c9cbe7b9507c483d222f9. They remain separate loader errors. Their logs contain no explanation for rc=-9.','', 'groups.md lists all 202 refused programs by first checker error and application, and separately lists the generation timeout and two loader errors. vlog-summary.tsv was produced with coordinator/tools/vlog.py before reading error-log excerpts.','', 'Next: assign one refusal group from groups.md to the next single-problem task. For the remaining census blockers, start from post-JnVyYp in generation.jsonl and the two rc=-9 loader records in loader-records.jsonl; investigate the generation phase and guest process termination from retained run logs before scheduling any new load. No new accepted-to-refused bisection is indicated by these comparisons.'])
(OUT/'README.md').write_text('\n'.join(lines)+'\n')
shutil.copyfile(__file__,OUT/'prepare-receipt.py')
print((OUT/'counts.tsv').read_text())
print((OUT/'provenance-audit.txt').read_text())
print('groups',len(groups),'refused',sum(len(v) for (a,s,e),v in groups.items() if s=='refused'))
