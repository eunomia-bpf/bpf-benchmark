from pathlib import Path
import json,csv,subprocess,collections,shutil,datetime,tarfile,hashlib
R=Path('/workspaces/kprog-raw/arefresh');D=R/'receipt';D.mkdir(exist_ok=True);T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');b=json.loads((R/'before.json').read_text());rec=json.loads((R/'records.json').read_text()) if (R/'records.json').exists() else {};source=(R/'source-commit.txt').read_text().strip();verify=(R/'verify-commit.txt').read_text().strip()
def tsv(name,fields,rows):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fields,delimiter='\t');w.writeheader();w.writerows(rows)
rows=[];logs=set();summaries=[];groups=collections.Counter()
for key in b['selected']:
 x=rec.get(key,{});status=x.get('status','generation-pending');r=dict(request=key,application=b['requests'][key].split('\t')[1],source_commit=source,verdict=status,comparison=x.get('comparison',''),previous_B=x.get('previous_B',''),B=x.get('B',''),mode=x.get('mode',''),log=x.get('log',''),verdict_source_commit='',previous_source_commit='',B_instruction='',first_refusal='',processed='',stack='')
 for field,path in [('previous_source_commit',x.get('previous_B','')),('verdict_source_commit',x.get('index',{}).get('object',x.get('B','')) if x.get('log') else '')]:
  if path:
   gp=Path(path).parent/'gen.json'
   if gp.exists():r[field]=json.loads(gp.read_text()).get('source_commit','')
 if x.get('log'):
  log=Path(x['log']);assert log.exists();logs.add(log)
  s=subprocess.check_output(['python3',str(T/'vlog.py'),str(log)],text=True,stdin=subprocess.DEVNULL).strip();summaries.append(s);a=s.split('\t');assert len(a)==6,a
  r.update(B_instruction=a[2],first_refusal=a[3],processed=a[4].split('=',1)[1],stack=a[5].split('=',1)[1]);groups[(r['application'],status,a[3])]+=1
 elif status not in ('accepted','refused'):
  reason=''
  gp=R/'gen'/key/'generation.log'
  if status=='generation-error' and gp.exists():
   for ln in gp.read_text(errors='replace').splitlines():
    if not ln.startswith('{'):continue
    try:cmd=json.loads(ln)
    except ValueError:continue
    if cmd.get('returncode'):
     reason='; '.join(q.split('.mir:',1)[-1] for q in cmd.get('stderr','').splitlines() if 'error:' in q and len(q)>70)[:600]
   r['first_refusal']=reason.split(' named ',1)[0] if reason else 'generation process failed; see generation log'
  groups[(r['application'],status,r['first_refusal'])]+=1
 rows.append(r)
tsv('programs.tsv',list(rows[0]),rows)
tsv('first-refusal-groups.tsv',['application','verdict','first_refusal','count'],[dict(application=a,verdict=v,first_refusal=f,count=n) for (a,v,f),n in sorted(groups.items())])
counts=[]
for co in ['arange','aframe','union']:
 keys=[k for k in b['cohort_keys'] if co=='union' or co in b['cohorts'][b['requests'][k].split('\t')[2]]]
 for app in ['tetragon','tracee']:
  ks=[k for k in keys if b['requests'][k].split('\t')[1]==app];before=sum(k in b['retained_acceptances'] for k in ks);after=before+sum(rec.get(k,{}).get('status')=='accepted' for k in ks if k not in b['retained_acceptances']);pending=sum(k not in b['retained_acceptances'] and rec.get(k,{}).get('status') not in ('accepted','refused') for k in ks)
  counts.append(dict(cohort=co,application=app,total=len(ks),before=before,after=after,pending=pending))
tsv('counts.tsv',list(counts[0]),counts)
(D/'vlog-summary.tsv').write_text('\n'.join(summaries)+'\n')
for n in ['before.json','records.json','jobs.json','source-commit.txt','verify-commit.txt','requests.tsv','generate.sh','setup.py','driver.py','server.py','load.py','report.py','source-audit.json','finalize.py','retained-acceptances.tsv','snapshot.py','finalize.pid']:
 if (R/n).exists():shutil.copyfile(R/n,D/n)
with tarfile.open(D/'evidence.tar.gz','w:gz') as t:
 for i,log in enumerate(sorted(logs)):t.add(log,arcname=f'logs/{i:03d}-{log.name}',recursive=False)
 for p in sorted(R.glob('results/*/*-spark-identity.json')):t.add(p,arcname='identities/'+p.name,recursive=False)
 for p in sorted((R/'gen').glob('*/gen.json')):
  t.add(p,arcname='generation/'+p.parent.name+'/gen.json',recursive=False)
  if json.loads(p.read_text())['status']!='generated':t.add(p.parent/'generation.log',arcname='generation/'+p.parent.name+'/generation.log',recursive=False)
 for p in sorted((R/'contexts').glob('*.json')) if (R/'contexts').exists() else []:t.add(p,arcname='contexts/'+p.name,recursive=False)
actual=sum(x.get('mode')=='one-changed-B-load' for x in rec.values());retained=sum(x.get('mode')=='retained-index' for x in rec.values());settled=(R/'driver.done').exists();complete=len(rec)==len(b['selected']) and all(x.get('status') in ('accepted','refused') for x in rec.values());stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
lines=['# Arm64 range and frame refresh','',f'Source commit: {source}. Verification-tool commit: {verify}. Snapshot: {stamp}.','',f'The two cohorts contain {len(b["cohort_keys"])} unique requests. {len(b["retained_acceptances"])} accepted requests retained their verdicts with zero generation and zero load. The remaining {len(b["selected"])} requests are generated at the pinned source commit.','', '| Cohort | Application | Before | After | Pending |','| --- | --- | --- | --- | --- |']
for c in counts:lines.append(f'| {c["cohort"]} | {c["application"]} | {c["before"]}/{c["total"]} | {c["after"]}/{c["total"]} | {c["pending"]} |')
lines+=['',f'This snapshot records {actual} first loads of changed B and {retained} index reuses. programs.tsv binds each scoped request to source, B, comparison, verdict and first refusal; first-refusal-groups.tsv groups the remaining outcomes. Raw artifacts and active logs are retained at /workspaces/kprog-raw/arefresh/. Evidence includes generation records, request contexts, stock-checker logs and Spark identities.','', 'Production changes: zero. Timing runs: zero. A semantic refusal is recorded as refused.','', 'Completed.' if complete else ('Generation and loading finished. Generation errors require follow-up; result.md records the next step.' if settled else 'Generation and first loads continue in the background. result.md records process identities and the next collection step.')]
(D/'README.md').write_text('\n'.join(lines)+'\n')
state=dict(snapshot=stamp,complete=complete,actual_loads=actual,index_reuses=retained,statuses=dict(collections.Counter(x.get('status') for x in rec.values())),counts=counts)
(D/'closeout.json').write_text(json.dumps(state,indent=2)+'\n');print(json.dumps(state))
