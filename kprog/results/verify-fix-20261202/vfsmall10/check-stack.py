from pathlib import Path
import json,sys,csv,collections
p=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10/pointer-consistent')
b=p.parent.parent/'vfsmall8'
mode=sys.argv[1]
rows=[l.split('\t') for l in (p/('requests.tsv' if mode=='all' else mode+'.tsv')).read_text().splitlines() if l.split('\t')[3]]
before=json.loads((b/'before.json').read_text())
for f in (b/'verdicts').glob('*.json'):
 r=json.loads(f.read_text())
 if r['status']=='accepted' and r['key'] in before:before[r['key']]['status']='accepted'
# A completed prior writer's receipt defines the parent's additional accepted set.
prior=Path('kprog/results/verify-fix-20261202/vfscalar11/verdicts.tsv')
if prior.is_file():
 for r in csv.DictReader(prior.open(),delimiter='\t'):
  k=r['run']+'-'+r['post']
  if k in before and r['status']=='accepted':before[k]['status']='accepted'
results={r[0]+'-'+r[2]:json.loads((p/'verdicts'/(r[0]+'-'+r[2]+'.json')).read_text()) for r in rows}
lost=[k for k,r in results.items() if before[k]['status']=='accepted' and r['status']!='accepted']
(p/(mode+'-lost.json')).write_text(json.dumps(lost,indent=2)+'\n')
(p/'before.json').write_text(json.dumps(before,indent=2)+'\n')
print(mode,len(results),dict(collections.Counter(r['status'] for r in results.values())),'lost',lost,flush=True)
assert not lost,lost
if mode=='all':assert len(results)==388,len(results)
