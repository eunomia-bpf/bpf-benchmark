from pathlib import Path
from collections import Counter,defaultdict
import csv,json,gzip,shutil,subprocess,datetime
R=Path('/workspaces/kprog-raw/xcensus21');M=Path('/workspaces/repository');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');D=R/'receipt';D.mkdir(exist_ok=True)
source=(R/'source-commit.txt').read_text().strip();identity=json.loads((R/'verification-identity.json').read_text());base=json.loads((R/'baseline.json').read_text());added={r['post']:r for r in json.loads((R/'retained-new.json').read_text())};scope={r['post'] for r in json.loads((R/'prior-pending.json').read_text())};dec={d['post']:d for d in (json.loads(p.read_text()) for p in (R/'decisions').glob('*.json'))};rows=[];counts=defaultdict(Counter);groups=defaultdict(list)
for b in base:
 r=dict(b);post=b['post'];app=b['app'];c=counts[app];c['total']+=1;c['before_accepted']+=b['status']=='accepted'
 if post in added:
  a=added[post];r.update(status='accepted',mode='retained-landed-acceptance',B=a['B'],context=a['context'],verifier_log=a['log'],source_commit=a['source_commit'],landed_source_commit=a['landed_source_commit'],source_evidence=a['receipt'],comparison=a['comparison'],latest_retained_B=a['retained_B'],verify_commit='51e11ad5acc04c419f38dc52ae55046b121356b1',refusal='',B_index='',processed='',error='');c['landed_retained_gains']+=1
 elif post in scope:
  d=dec.get(post,dict(status='pending-generation',mode='pending',source_commit=source));r.update(status=d['status'],mode=d.get('mode',''),source_commit=d.get('source_commit',source),B=d.get('object',''),context=d.get('context',''),verifier_log=d.get('verifier_log',''),comparison=d.get('latest_comparison',''),latest_retained_B=d.get('latest_retained',{}).get('object',''),verify_commit=d.get('verify_commit',''),source_diff=d.get('source_diff',''),source_evidence=d.get('gen_json',''),error=d.get('error',''),refusal='',B_index='',processed='')
  if r['status']=='accepted':c['refresh_gains']+=1
  if r['status']=='refused' and r['verifier_log']:
   p=subprocess.run(['python3',str(T/'vlog.py'),r['verifier_log']],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);v=p.stdout.rstrip('\n').split('\t');r.update(refusal=v[3] if len(v)>3 else '',B_index=v[2] if len(v)>2 else '',processed=v[4] if len(v)>4 else '')
  if r['mode']=='retained-bsame':r['verify_commit']=d['retained_receipt'].get('verify_commit','')
  if r['mode']=='retained-index' and not r['verify_commit']:
   h=d['vindex_lookup'];r['verify_commit']='retained log: '+h['log']
 c[r['status']]+=1;r['transition']=b['status']+' -> '+r['status'];r['phase']='refresh2' if post in scope else 'retained-prior';rows.append(r)
 if r['status']!='accepted':groups[(app,r['status'],r.get('refusal') or r.get('error') or '')].append(post)
def table(n,rs,fields):
 with (D/n).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',extrasaction='ignore',lineterminator='\n');w.writeheader();w.writerows(rs)
fields=list(rows[0]);assert len(rows)==385 and len({r['post'] for r in rows})==385
pending=[r for r in rows if r['post'] in scope and r['status'] not in ('accepted','refused','generation-error')];cohort=[r for r in rows if r['post'] in scope]
table('verdicts.tsv',rows,fields);table('cohort.tsv',cohort,fields);table('pending.tsv',pending,fields);table('decided.tsv',[r for r in cohort if r not in pending],fields)
cr=[dict(app=a,**{k:c[k] for k in ['total','before_accepted','landed_retained_gains','refresh_gains','accepted','refused','generation-error','pending-generation','pending-load','load-unresolved']}) for a,c in sorted(counts.items())];table('counts.tsv',cr,list(cr[0]));table('remaining-groups.tsv',[dict(app=k[0],status=k[1],first_refusal=k[2],count=len(v),requests=','.join(v)) for k,v in sorted(groups.items())],['app','status','first_refusal','count','requests'])
for n in ['all-requests.tsv','requests.tsv','source-commit.txt','verification-identity.json','session-start.txt','prepare.py','retain.py','load.py','inputs.py','generate.sh','controller.sh','report.py','compiler.sha256','generation-start.txt','generation.rc','generation-end.txt','controller-end.txt','generate.pid','generation-worker.pid','controller.pid','guest-launch.pid','processes.json','closeout.json','worktree-cleanup.log']:
 if (R/n).exists():shutil.copyfile(R/n,D/n)
for n in ['baseline.json','retained-new.json','prior-pending.json','input-sha256.json','vindex-operations.jsonl','load-attempts.jsonl']:
 if (R/n).exists():
  with gzip.open(D/(n+'.gz'),'wb') as f:f.write((R/n).read_bytes())
for n,ps in [('decisions.jsonl.gz',(R/'decisions').glob('*.json')),('generation-identities.jsonl.gz',(R/'gen').glob('*/gen.json'))]:
 with gzip.open(D/n,'wt') as f:
  for p in ps:f.write(json.dumps(dict(path=str(p),**json.loads(p.read_text())))+'\n')
summary=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_commit=source,verify_commit=identity['commit'],prior_accepted=sum(c['before_accepted'] for c in cr),landed_retained_gains=len(added),new_acceptances=sum(c['refresh_gains'] for c in cr),accepted=sum(c['accepted'] for c in cr),total=385,cohort=84,generated=len(list((R/'gen').glob('*/gen.json'))),decisions=dict(Counter(r['status'] for r in cohort)),modes=dict(Counter(r['mode'] for r in cohort)),pending=len(pending),generation_done=len(list((R/'gen').glob('*/gen.json')))==79,generation_exit_status=(R/'generation.rc').read_text().strip() if (R/'generation.rc').exists() else None,controller_done=(R/'controller-end.txt').exists(),counts=cr)
(D/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps({k:v for k,v in summary.items() if k!='counts'}));print('\n'.join(f"{r['app']} {r['before_accepted']}/{r['total']} -> {r['accepted']}/{r['total']}" for r in cr))
