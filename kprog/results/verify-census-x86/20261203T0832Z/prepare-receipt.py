from pathlib import Path
from collections import Counter,defaultdict
import csv,json,subprocess,hashlib,datetime,shutil
R=Path('/workspaces/kprog-raw/xcensus8');M=Path('/workspaces/repository');D=R/'receipt';D.mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
readtsv=lambda p:list(csv.DictReader(open(p),delimiter='\t'))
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
 for field,label in [('baseline','20261202-baseline'),('census_0600','20261203T0600Z'),('retained_after_bcc','after-xcensus6')]:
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
complete=len(decisions)==len(rows) and (R/'loads.complete').exists()
now=datetime.datetime.now(datetime.timezone.utc).isoformat();source=(R/'source-commit.txt').read_text().strip();total=counts[-1]
text=f'''# x86 census refresh at {source[:10]}

Snapshot: {now}. Raw run: `/workspaces/kprog-raw/xcensus8/`. Fixed generation source: `{source}`. Verification utility commit: `{(R/'verify-commit.txt').read_text().strip()}`. Status: {'complete' if complete else 'in progress'}; {len(generation)}/388 generation records and {len(decisions)}/391 decisions. There are 388 requests with P and three without P.

Every new B is generated from the task worktree. A SHA-256 match with a retained B keeps that B's existing loader verdict; a changed B receives one load attempt in a 3 GiB, 2-vCPU guest with two loader workers on CPUs 8-9. The byte comparison uses the complete generated B object. Generation started with six workers on CPUs 8-19. At 07:57Z the task process groups used 5,372 MiB resident memory, above the 4 GiB task allocation. The generation group was stopped and resumed with two workers; all 111 completed generation records and existing loader outcomes were kept. The packet-bounds binary is a fixed task copy whose SHA-256 is in `compiler.sha256`. `source_commit` and source diff come from each gen.json; `verify_commit` identifies the utility used by the named loader record, including retained verdicts.

| Application | 12-02 baseline accepted/loaded | 0600Z census accepted/loaded | After previous BCC repair accepted | This snapshot accepted/loaded | Pending | Generation errors | Byte-identical inherited | New loads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
'''
for x in counts:text+=f"| {x['application']} | {x['baseline_accepted']}/{x['baseline_loaded']} | {x['census_0600_accepted']}/{x['census_0600_loaded']} | {x['retained_after_bcc_accepted']} | {x['accepted']}/{x['loaded']} | {x['pending']} | {x['generation_error']} | {x['byte_identical']} | {x['new_loads']} |\n"
text+="""
Retained ledger with completed outcomes applied (each pending program keeps its source-specific retained record):

| Application | Accepted / loaded |
|---|---:|
"""
for x in counts:text+=f"| {x['application']} | {x['ledger_accepted']}/{x['ledger_loaded']} |"+chr(10)
if not complete:text+='\nThe snapshot table reports completed outcomes. The retained-ledger table also carries forward the named earlier results for pending programs. Pending requests have no current census verdict.\n'
text+='\n## Transitions\n\n'
for label in ('20261202-baseline','20261203T0600Z','after-xcensus6'):
 text+=f'Comparison {label}:\n\n'
 for a,b in [('refused','accepted'),('accepted','refused')]:
  changes=[x for x in trans if x['comparison']==label and x['before']==a and x['after']==b]
  text+=f"- {a} to {b}: "+(', '.join(x['app']+' `'+x['post']+'`' for x in changes) if changes else 'none among completed outcomes')+'.\n'
 text+='\n'
text+='''## Previous regression and generation evidence

`5703027559f9294c387e51a8d321792429d81815` introduced the two BCC losses, `post-12BpXc` and `post-hrK7nx`; `9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3` repaired them. Receipt `560e2f4cb7f21dccd5624697df549aa3799078a2`, `kprog/results/verify-tasks/xcensus6/`, records both newly generated repaired programs accepted, 6,822 processed each, and 22/25 BCC accepted with zero losses among the previous 20 accepted.

The 0600Z census records `post-JnVyYp` failing during llc-18 object emission of packed MIR because the configured 4096-byte BPF stack limit was exceeded. That retained generation error has no loader verdict. This refresh records its new generation outcome independently in `verdicts.tsv` when generation ends.

## Evidence and continuation

`verdicts.tsv` has all 391 requests, generation identities, exact B hashes, loader paths, first checker messages, B index, processed instructions, and both baseline statuses. `generation.jsonl` preserves completed gen.json files. `transitions.tsv` includes status changes against both requested references and the preceding BCC repair. `groups.md` groups first refusals and generation errors. The first view of every new verifier log is the one-line `vlog.py` summary retained in the raw run and `vlog-summary.tsv`.

'''
losses=[x['post'] for x in trans if x['comparison']=='after-xcensus6' and x['before']=='accepted' and x['after']!='accepted']
text+='New accepted-to-refused requests compared with the retained census after the BCC repair: '+(', '.join(losses) if losses else 'none among completed outcomes')+'.\n\n'
text+=('Next: assign any new accepted-to-refused request separately for historical isolation, then consume these per-program results in the coordinator census.\n' if complete else 'Next: poll the existing generation and loader processes using `generation.pid`, `loads.pid`, `generation.log`, and `loads.log`; keep the current task worktree until those jobs finish. Then run `/workspaces/kprog-raw/xcensus8/prepare-receipt.py` once, inspect complete counts and transitions, isolate only new accepted-to-refused requests, and commit the final census receipt. Generation source and loader jobs remain the existing run.\n')
(D/'README.md').write_text(text)
print('complete',complete,'generation',len(generation),'decisions',len(decisions));print(json.dumps(counts[-1],sort_keys=True))
