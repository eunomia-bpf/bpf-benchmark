# Initial extraction helper. Final selection is preserved in baseline-accepted.json and selection-history.json.
from pathlib import Path
import csv,json,collections,subprocess
M=Path('/workspaces/repository');R=Path('/workspaces/kprog-raw/xcensus19');P=M/'kprog/results/verify-census-x86/20261204T0137Z-fixed-master'
rows=[x.split('\t') for x in (R/'all-requests.tsv').read_text().splitlines()];by={r[2]:r for r in rows};accept={};observed={}
def add(post,status,row,receipt):
 if post in by:
  observed.setdefault(post,[]).append(dict(row,receipt=str(receipt)))
  if status=='accepted':accept.setdefault(post,[]).append(dict(row,receipt=str(receipt)))
for r in csv.DictReader((P/'verdicts.tsv').open(),delimiter='\t'):
 if r['before_landed_accepted']=='True':add(r['post'],'accepted',r,P)
 add(r['post'],r['status'],r,P)
for p in sorted((M/'kprog/results/verify-tasks').glob('x*/*.tsv')):
 try:rs=list(csv.DictReader(p.open(),delimiter='\t'))
 except Exception:continue
 for r in rs:
  post=r.get('post',r.get('request',''));status=next((r[k] for k in ['after_status','after','status','verdict'] if k in r),'')
  if status not in ('accepted','refused','generation-error'):continue
  if not any(r.get(k) for k in ['verifier_log','log','after_log','retained_log','after_B','B','B_object']):continue
  add(post,status,r,p)
(R/'baseline-accepted.json').write_text(json.dumps(accept,indent=2));(R/'baseline-observations.json').write_text(json.dumps(observed,indent=2))
(R/'requests.tsv').write_text(''.join('\t'.join(r)+'\n' for r in rows if r[2] not in accept))
print('accepted',len(accept),'remaining',len(rows)-len(accept));print('per app',dict(collections.Counter(by[p][1] for p in accept)))
