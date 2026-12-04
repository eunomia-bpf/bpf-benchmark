from pathlib import Path
from collections import Counter,defaultdict
import json,csv,subprocess,datetime,shutil,gzip
R=Path('/workspaces/kprog-raw/xcensus19');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');D=R/'receipt';D.mkdir(exist_ok=True)
source=(R/'source-commit.txt').read_text().strip();identity=json.loads((R/'verification-identity.json').read_text())
accepted=json.loads((R/'baseline-accepted.json').read_text());old={r['post']:r for r in csv.DictReader(open('/workspaces/repository/kprog/results/verify-census-x86/20261204T0137Z-fixed-master/verdicts.tsv'),delimiter='\t')}
prior={r['post']:r for r in json.loads(Path('/workspaces/kprog-raw/xcensus18/baseline.json').read_text())}
dec={d['post']:d for d in (json.loads(p.read_text()) for p in (R/'decisions').glob('*.json'))};out=[];counts=defaultdict(Counter);groups=defaultdict(list)
def table(name,rows,fields):
 with (D/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rows)
for line in (R/'all-requests.tsv').read_text().splitlines():
 row=line.split('\t');post=row[2];app=row[1];b=old[post];c=counts[app];c['total']+=1
 if post in accepted:
  evidence=accepted[post][0];src=evidence.get('source_commit',evidence.get('generator_commit',evidence.get('generated_source_commit','')))
  log=evidence.get('verifier_log',evidence.get('log',''));obj=evidence.get('B',evidence.get('B_object',evidence.get('object','')))
  source_diff='';source_evidence=evidence.get('receipt','');landed_source_commit=''
  if not src and obj:
   gp=Path(obj).parent/'gen.json'
   if gp.exists():
    meta=json.loads(gp.read_text());src=meta.get('source_commit','');source_diff=meta.get('source_diff','');source_evidence=str(gp)
   rp=Path(evidence.get('receipt','')).parent/'source-identities.json'
   if rp.is_file():landed_source_commit=json.loads(rp.read_text()).get('production_commit','')
  if evidence.get('before_landed_accepted')=='True':
   pb=prior[post];src=pb.get('accepted_master_commit','');log=pb.get('accepted_verifier_log','');obj=''
  d=dict(status='accepted',mode='retained-acceptance',source_commit=src,source_diff=source_diff,source_evidence=source_evidence,landed_source_commit=landed_source_commit,verifier_log=log,object=obj)
  c['before_accepted']+=1;transition='retained-acceptance'
 else:
  d=dec.get(post,dict(status='pending-generation',source_commit=source,mode='pending'))
  transition=b['status']+' -> '+d['status'];c['refreshed']+=1
  if d['status']=='accepted':c['gained']+=1
 c[d['status']]+=1
 log=d.get('verifier_log','');summary=['','','','','','']
 if log and Path(log).exists() and d['status']=='refused':
  p=subprocess.run(['python3',str(T/'vlog.py'),log],stdin=subprocess.DEVNULL,capture_output=True,text=True)
  summary=p.stdout.strip().split('\t')
  if p.returncode:summary=['','','',p.stderr[:180]]
 error=summary[3] if len(summary)>3 else d.get('error','')
 if d['status'] not in ('accepted',):groups[(app,d['status'],error)].append(post)
 out.append(dict(app=app,post=post,entry=row[3],before=b['status'],status=d['status'],source_commit=d.get('source_commit',source),transition=transition,mode=d.get('mode',''),B=d.get('object',''),latest_retained_B=d.get('latest_retained',{}).get('object',''),comparison=d.get('latest_comparison',''),verifier_log=log,verify_commit=d.get('verify_commit',identity['commit'] if d.get('mode')=='first-load' else ''),refusal=error,B_index=summary[2] if len(summary)>2 else '',processed=summary[4] if len(summary)>4 else '',context=d.get('context',''),error=d.get('error',''),source_diff=d.get('source_diff',''),source_evidence=d.get('source_evidence',d.get('gen_json','')),landed_source_commit=d.get('landed_source_commit','')))
table('verdicts.tsv',out,list(out[0]))
pending=[d for d in out if d['status'].startswith('pending-')]
table('pending.tsv',pending,list(out[0]))
decided=[d for d in out if d['post'] not in accepted and d['status'] in ('accepted','refused','generation-error')]
table('decided.tsv',decided,list(out[0]))
cr=[dict(app=app,**{k:c[k] for k in ['total','before_accepted','accepted','gained','refused','generation-error','pending-generation','pending-load','load-unresolved','refreshed']}) for app,c in sorted(counts.items())];table('counts.tsv',cr,list(cr[0]))
gr=[dict(app=k[0],status=k[1],first_refusal=k[2],count=len(v),requests=','.join(v)) for k,v in sorted(groups.items())];table('remaining-groups.tsv',gr,['app','status','first_refusal','count','requests'])
for name in ['all-requests.tsv','requests.tsv','source-commit.txt','verification-identity.json','baseline-build.py','report.py','prepare.py','retain.py','load.py','generate.sh','controller.sh','supplement.sh','initial-generation-requests.tsv','selection-history.json','candidate-only-exclusions.json']:
 shutil.copyfile(R/name,D/name)
for name in ['baseline-accepted.json','baseline-observations.json']:
 with gzip.open(D/(name+'.gz'),'wb') as f:f.write((R/name).read_bytes())
for name in ['input-sha256.json','generate.pid','controller.pid','supplement.pid','generation-worker.pid','guest-launch.pid','generation.rc','generation-end.txt','generation-all-end.txt','controller-end.txt','compiler.sha256','generation-start.txt']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for name in ['vindex-operations.jsonl','load-attempts.jsonl']:
 if (R/name).exists():
  with gzip.open(D/(name+'.gz'),'wb') as f:f.write((R/name).read_bytes())
with gzip.open(D/'generation-identities.jsonl.gz','wt') as f:
 for p in (R/'gen').glob('*/gen.json'):f.write(json.dumps(dict(gen_json=str(p),**json.loads(p.read_text())))+'\n')
with gzip.open(D/'decisions.jsonl.gz','wt') as f:
 for d in dec.values():f.write(json.dumps(d)+'\n')
summary=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=source,retained_acceptances=len(accepted),refresh_requests=385-len(accepted),counts=cr,decision_counts=dict(Counter(d['status'] for d in dec.values())),generation_done=(R/'generation.rc').exists(),controller_done=(R/'controller-end.txt').exists())
(D/'progress.json').write_text(json.dumps(summary,indent=2))
summary.update(closeout='partial-stopped',decided_refresh=len(decided),pending_refresh=len(pending),stop_record=str(R/'xcensus20-stop.json'))
(D/'progress.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='counts'}))
print('\n'.join(f"{r['app']} {r['before_accepted']}/{r['total']} -> {r['accepted']}/{r['total']}" for r in cr))
