from pathlib import Path
import csv,json,subprocess,collections,datetime
R=Path('/workspaces/kprog-raw/acensus24');W=Path('/var/tmp/kprog-worktrees/kprog-acensus24');ROOT=Path('/workspaces/repository')
b=list(csv.DictReader((ROOT/'kprog/results/verify-census-arm64/20261203T200633Z/verdicts.tsv').open(),delimiter='\t'));idx=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'));accepted={r['key'] for r in b if r['status']=='accepted'};by={r['key']:r for r in b};imports={}
for x in sorted(idx,key=lambda x:x['time']):
 if x['request'] in by and x['verdict']=='accepted':
  accepted.add(x['request'])
  if by[x['request']]['status']!='accepted':imports[x['request']]=x
req={}
for l in Path('/workspaces/kprog-raw/acensus2/requests.tsv').read_text().splitlines():
 r=l.split('\t');req[r[0]+'-'+r[2]]=l
assert set(by)<=set(req)
selected=[r['key'] for r in b if r['key'] not in accepted]
(R/'requests.tsv').write_text(''.join(req[k]+'\n' for k in selected))
(R/'before.json').write_text(json.dumps(dict(rows=b,retained_acceptances=sorted(accepted),imports=imports,selected=selected,requests=req),indent=2)+'\n')
head=subprocess.check_output(['git','-C',str(W),'rev-parse','HEAD'],text=True).strip();(R/'source-commit.txt').write_text(head+'\n');(R/'jobs.json').write_text('[]\n')
(R/'receipt-path.txt').write_text('kprog/results/verify-census-arm64/'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-refresh\n')
print('pinned',head,'retained accepted',len(accepted),'selected',len(selected))
