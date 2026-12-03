from pathlib import Path
from collections import Counter,defaultdict
import csv,json,subprocess,hashlib,datetime,shutil
R=Path('/workspaces/kprog-raw/xcensus10');M=Path('/workspaces/repository');D=R/'receipt';D.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
readtsv=lambda p:list(csv.DictReader(open(p),delimiter='\t'))
stopped={x['post']:x for x in readtsv(R/'xcensus8-verdicts.tsv')}
base={x['post']:x for x in readtsv(M/'kprog/results/verify-baseline-20261202/verdicts.tsv')}
old={x['post']:x for x in readtsv(M/'kprog/results/verify-census-x86/20261203T0600Z/verdicts.tsv')}
retained={p:dict(x) for p,x in old.items()}
for line in (M/'kprog/results/verify-tasks/xcensus6/points.jsonl').read_text().splitlines():
 x=json.loads(line)
 if not x['phase'].startswith('point-'):
  retained[x['post']].update(status=x['verdict']['status'],loader_json=x['loader_record'],verifier_log=x['loader_log'],verify_commit=x['verification_tool_commit'],B_sha256=x['B_sha256'],gen_json=x['generation_record'],source_commit=x['generation']['source_commit'],source_diff=x['generation'].get('source_diff',''),source_equivalent_commit=x.get('candidate_commit',''))
decisions={x['key']:x for x in map(json.loads,(R/'decisions.jsonl').read_text().splitlines())} if (R/'decisions.jsonl').exists() else {}
# Use the retained one-line summaries and the new-load one-line summaries as the first log view.
summaries={}
for p in (Path('/workspaces/kprog-raw/xcensus7/vlog-summary.tsv'),R/'vlog-summary.tsv',M/'kprog/results/verify-tasks/xcensus6/vlog-summary.tsv',Path('/workspaces/kprog-raw/xcensus2/vlog-summary.tsv')):
 if p.exists():
  for line in p.read_text().splitlines():
   a=line.split('\t')
   if len(a)>=6:summaries[a[0]]=a[1:]

unknown=sorted({x['verifier_log'] for x in decisions.values() if x['mode'] in ('new-load','byte-identical') and x['verifier_log'] not in summaries})
if unknown:
 text=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*unknown],stdin=subprocess.DEVNULL,text=True)
 (R/'inherited-vlog-summary.tsv').write_text(text)
 for line in text.splitlines():
  a=line.split(chr(9));summaries[a[0]]=a[1:]

rows=[];generation=[];logs=[]
for line in (R/'requests.tsv').read_text().splitlines():
 r=line.split('\t');run,app,post,entry=r[:4];key=run+'-'+post
 out=dict(run=run,app=app,post=post,entry=entry,baseline=base.get(post,{}).get('status','without-P'),census_0600=old[post]['status'],retained_after_bcc=retained[post]['status'],status='pending-generation',mode='pending',source_commit='',source_commit_end='',source_diff='',verify_commit='',rc='',error='',B='',processed='',stack='',gen_json='',loader_json='',verifier_log='',B_sha256='',retained_gen_json='')
 gj=R/'gen'/key/'gen.json'
 g=None
 if gj.exists():
  try:g=json.loads(gj.read_text())
  except json.JSONDecodeError:pass
 if g:
  generation.append(dict(key=key,generation=g))
  out.update(gen_json=str(gj),source_commit=g['source_commit'],source_commit_end=g.get('source_commit_end',''),source_diff=g.get('source_diff',''))
  if g['status']=='error':out.update(status='generation-error',error=g.get('error_head') or g.get('error',''))
  else:out.update(status='pending-load',B_sha256=sha(gj.parent/'trusted_x86.bpf.o'))
 if not entry:out.update(status='without-P',mode='without-P')
 x=decisions.get(key)
 if x:
  out['mode']=x['mode']
  if x['mode'] in ('new-load','byte-identical'):
   v=json.loads(Path(x['loader_json']).read_text())
   out.update(status=v['status'],rc=v.get('rc',''),verify_commit=x['verify_commit'],loader_json=x['loader_json'],verifier_log=x['verifier_log'],B_sha256=x['B_sha256'],retained_gen_json=x.get('retained_gen_json',''))
   summary=summaries.get(x['verifier_log'])
   if summary:
    out.update(B=summary[1],error=summary[2],processed=summary[3].removeprefix('processed='),stack=summary[4].removeprefix('stack='))
   elif x['mode']=='byte-identical':
    keep=old[post]
    assert keep['loader_json']==x['loader_json'],(post,'summary missing for retained BCC')
    out.update({k:keep[k] for k in ('B','error','processed','stack')})
   else:out['error']=v.get('error','')
   logs.append('\t'.join([post,x['verifier_log'],str(out['status']),str(out['B']),str(out['error']),str(out['processed']),str(out['stack'])]))
  elif x['mode']=='load-attempt-no-verdict':out.update(status=x['mode'],error='guest returned '+str(x['guest_rc'])+' without a loader JSON',loader_json=x['loader_json'])
 out.update(stopped_snapshot=stopped[post]['status'],stopped_source_commit=stopped[post]['source_commit'])
 out.update(retained_source_commit=retained[post]['source_commit'],retained_source_diff=retained[post]['source_diff'],retained_source_equivalent_commit=retained[post].get('source_equivalent_commit',''),retained_source_gen_json=retained[post]['gen_json'],retained_source_B_sha256=retained[post]['B_sha256'],retained_source_loader_json=retained[post]['loader_json'])
 out['error']=out['error'].replace('\n',' | ').replace('\t',' ')
 rows.append(out)
def table(path,items,cols):
 with (D/path).open('w') as f:
  w=csv.DictWriter(f,fieldnames=cols,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(items)
table('verdicts.tsv',rows,list(rows[0]))
(D/'generation.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in generation))
(D/'vlog-summary.tsv').write_text('request\tverifier_log\tstatus\tB\terror\tprocessed\tstack\n'+'\n'.join(logs)+'\n')
apps=sorted({x['app'] for x in rows});counts=[]
for app in apps:
 subset=[x for x in rows if x['app']==app]
 c=dict(application=app,requests=len(subset),baseline_accepted=sum(x['baseline']=='accepted' for x in subset),baseline_loaded=sum(x['baseline'] in ('accepted','refused') for x in subset),census_0600_accepted=sum(x['census_0600']=='accepted' for x in subset),census_0600_loaded=sum(x['census_0600'] in ('accepted','refused') for x in subset),retained_after_bcc_accepted=sum(x['retained_after_bcc']=='accepted' for x in subset),accepted=sum(x['status']=='accepted' for x in subset),loaded=sum(x['status'] in ('accepted','refused') for x in subset),refused=sum(x['status']=='refused' for x in subset),generation_error=sum(x['status']=='generation-error' for x in subset),without_P=sum(x['status']=='without-P' for x in subset),new_loads=sum(x['mode']=='new-load' for x in subset),byte_identical=sum(x['mode']=='byte-identical' for x in subset),ledger_accepted=sum((x['retained_after_bcc'] if x['status'].startswith('pending') else x['status'])=='accepted' for x in subset),ledger_loaded=sum((x['retained_after_bcc'] if x['status'].startswith('pending') else x['status']) in ('accepted','refused') for x in subset),pending=sum(x['status'].startswith('pending') for x in subset),load_attempt_no_verdict=sum(x['status']=='load-attempt-no-verdict' for x in subset))
 counts.append(c)
counts.append(dict(application='Total',**{k:sum(x[k] for x in counts) for k in counts[0] if k!='application'}))
table('counts.tsv',counts,list(counts[0]))
trans=[]
for x in rows:
 for field,label in [('baseline','20261202-baseline'),('census_0600','20261203T0600Z'),('retained_after_bcc','after-xcensus6'),('stopped_snapshot','stopped-d57162001f')]:
  a,b=x[field],x['status']
  if a!=b and b in ('accepted','refused','generation-error','load-attempt-no-verdict'):
   trans.append(dict(comparison=label,app=x['app'],post=x['post'],before=a,after=b,source_commit=x['source_commit'],verify_commit=x['verify_commit'],gen_json=x['gen_json'],loader_json=x['loader_json']))
table('transitions.tsv',trans,['comparison','app','post','before','after','source_commit','verify_commit','gen_json','loader_json'])
groups=defaultdict(list)
for x in rows:
 if x['status'] in ('refused','generation-error','load-attempt-no-verdict'):groups[(x['app'],x['status'],x['error'])].append(x['post'])
(D/'groups.md').write_text('# First refusals and generation errors by application\n\n'+'\n\n'.join(f'## {app}: {status}; {len(posts)} requests\n\n{error}\n\n'+', '.join(posts) for (app,status,error),posts in sorted(groups.items()))+'\n')
for name in ('requests.tsv','generate.sh','load_changed.py','source-commit.txt','verify-commit.txt','compiler.sha256','verification.sha256','prepare-receipt.py','audit.py'):
 shutil.copyfile(R/name,D/name)

now=datetime.datetime.now(datetime.timezone.utc).isoformat();source=(R/'source-commit.txt').read_text().strip();utility=(R/'verify-commit.txt').read_text().strip();total=counts[-1]
lines=['# x86 per-program census refresh', '',f'Snapshot: {now}. Generation source: `{source}`. Verification utility: `{utility}`. Raw output: `{R}/`. This snapshot contains completed outcomes and pending requests at that source.','', '| Application | 12-02 accepted/loaded | 0600Z accepted/loaded | Stopped-source accepted/loaded | Current accepted/loaded | Pending | Generation errors |', '|---|---:|---:|---:|---:|---:|---:|']
for c in counts:
 st=[x for x in stopped.values() if c['application']=='Total' or x['app']==c['application']]
 lines.append(f"| {c['application']} | {c['baseline_accepted']}/{c['baseline_loaded']} | {c['census_0600_accepted']}/{c['census_0600_loaded']} | {sum(x['status']=='accepted' for x in st)}/{sum(x['status'] in ('accepted','refused') for x in st)} | {c['accepted']}/{c['loaded']} | {c['pending']} | {c['generation_error']} |")
lines+=['','Both named predecessor process groups, 1621668 and 1561812, were terminated as requested. Their source-specific snapshot is preserved in xcensus8-counts.tsv and xcensus8-verdicts.tsv; xcensus8-attempts.tsv records all 120 load attempts, including post-8hwEv5 and post-CXLviq without loader JSON at interruption. Their outputs remain at /workspaces/kprog-raw/xcensus8/. The stopped worktree was saved and removed.','', 'The refreshed run has six generation workers on CPUs 8-19, a 6 GiB virtual-memory ceiling per subprocess, and a 3 GiB guest with two loader workers on CPUs 8-9. Native-link and packet-bounds are task-local binary copies, identified by compiler.sha256. Byte-identical retained B objects inherit their existing verdict. A byte-identical B assigned to the active xhelparg2 run waits for its recorded outcome. Verification source hashes are checked before and after each new-load batch.','', 'The original BCC losses post-12BpXc and post-hrK7nx were introduced by 5703027559f9294c387e51a8d321792429d81815 and repaired by 9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3. The xcensus6 receipt records both repaired requests accepted and 22/25 BCC accepted with no previous acceptance lost. The stopped source records 24/25 accepted. The refreshed source also records both repaired requests accepted, with 6,822 processed instructions each and stack depth 48; all 25 BCC requests have completed with 24 accepted.','', 'The five newer Katran/OTel losses were introduced by 0dfb182f7433a8621e0c722b020c5a6f2a2f02e1 and repaired by f1204c09b0413a27c1fa8d799b6cd8852dec0db9. The xregress2 receipt records five new acceptances. This census records its own source-specific B and verdicts.','', 'post-JnVyYp previously ended during packed-MIR llc-18 object emission because the configured 4096-byte BPF stack limit was exceeded. Its fresh generation is recorded independently when complete.','', 'verdicts.tsv includes every request, source commit, generated B hash, loader identity, first refusal, B index and processed instruction count. generation.jsonl preserves completed generation records. groups.md groups each first refusal by application; transitions.tsv compares completed outcomes with both requested baselines and the stopped source. New verifier logs are summarized with vlog.py before excerpts are read.','', 'Transitions among completed outcomes:']
for label in ('20261202-baseline','20261203T0600Z','stopped-d57162001f'):
 for a,b in [('refused','accepted'),('accepted','refused')]:
  items=[x['post'] for x in trans if x['comparison']==label and x['before']==a and x['after']==b]
  lines.append(f"- {label}, {a} to {b}: "+(', '.join(items) if items else 'none')+'.')
lines+=['','Next: continue the existing generation and load processes from generation.pid and loads.pid; run status.py and inspect generation.rc and loads.complete. When all decisions are present, run prepare-receipt.py, inspect counts.tsv and transitions.tsv, commit the complete receipt, then drop the unchanged xcensus10 worktree. Isolate only new accepted-to-refused requests.']
(D/'README.md').write_text(chr(10).join(lines)+chr(10))
for name in ('xcensus8-counts.tsv','xcensus8-verdicts.tsv','xcensus8-attempts.tsv','xcensus8-audit.txt','xcensus8-stop.json','xcensus8-stopped-processes.txt','status.py','load-attempted.txt','decisions.jsonl'):
 if (R/name).exists():shutil.copyfile(R/name,D/name)
attempts=(R/'load-attempted.txt').read_text().splitlines() if (R/'load-attempted.txt').exists() else []
assert len(attempts)==len(set(attempts))
for x in rows:
 if x['status'] not in ('accepted','refused'):continue
 g=json.loads(Path(x['gen_json']).read_text());v=json.loads(Path(x['loader_json']).read_text())
 assert (v['key'],v['app'])==(x['run']+'-'+x['post'],x['app'])
 assert sha(Path(x['gen_json']).parent/'trusted_x86.bpf.o')==x['B_sha256']
 assert g['source_commit']==source==g['source_commit_end'] and not g['source_diff'] and not g['source_diff_end']
(D/'provenance-audit.txt').write_text(f"Audited {total['loaded']} completed B hashes, request and application identities, generation source identities and {len(attempts)} unique new load attempts."+chr(10))
print(now,source,'accepted',total['accepted'],'loaded',total['loaded'],'pending',total['pending'])
