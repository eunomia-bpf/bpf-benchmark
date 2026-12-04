from pathlib import Path
import csv,json,subprocess,collections
R=Path('/workspaces/kprog-raw/arefresh');W=Path('/var/tmp/kprog-worktrees/kprog-arefresh');ROOT=Path('/workspaces/repository')
cohorts={}
for name,f in [('arange','arange6/cohort.tsv'),('aframe','aframe36/programs.tsv')]:
 for row in csv.DictReader((ROOT/'kprog/results/verify-tasks'/f).open(),delimiter='\t'):cohorts.setdefault(row['request'],[]).append(name)
req={}
for l in Path('/workspaces/kprog-raw/acensus2/requests.tsv').read_text().splitlines():
 row=l.split('\t');req[row[0]+'-'+row[2]]=l
idx=list(csv.DictReader(open('/workspaces/kprog-raw/coordinator/vindex.tsv'),delimiter='\t'))
accepted={x['request'] for x in idx if x['verdict']=='accepted'}
base=list(csv.DictReader((ROOT/'kprog/results/verify-census-arm64/20261204T091305Z-refresh/verdicts.tsv').open(),delimiter='\t'))
accepted|={x['key'] for x in base if x['status']=='accepted'}
keys=[k for k,l in req.items() if l.split('\t')[2] in cohorts];selected=[k for k in keys if k not in accepted]
assert len({req[k].split('\t')[2] for k in keys})==len(cohorts)
(R/'requests.tsv').write_text(''.join(req[k]+'\n' for k in selected));(R/'before.json').write_text(json.dumps(dict(selected=selected,requests=req,cohorts=cohorts,cohort_keys=keys,retained_acceptances=sorted(set(keys)&accepted)),indent=2)+'\n')
for f,args in [('source-commit.txt',['rev-parse','HEAD']),('verify-commit.txt',['log','-1','--format=%H','--','kprog/verify'])]:(R/f).write_text(subprocess.check_output(['git','-C',str(W),*args],text=True))
(R/'jobs.json').write_text('[]\n')
S=ROOT/'kprog/results/verify-census-arm64/20261204T091305Z-refresh'
for n in ['driver.py','server.py','load.py']:
 text=(S/n).read_text().replace('acensus24','arefresh').replace('ACENSUS24','AREFRESH').replace('19274','19384')
 (R/n).write_text(text)
print('pinned', (R/'source-commit.txt').read_text().strip(),'cohort',len(keys),'retained',len(keys)-len(selected),'selected',len(selected))
print('selected apps',dict(collections.Counter(req[k].split('\t')[1] for k in selected)))
