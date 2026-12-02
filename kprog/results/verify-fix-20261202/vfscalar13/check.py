from pathlib import Path
import csv,json,sys,os
r=Path(os.environ.get('TRIAL_ROOT','/workspaces/kprog-raw/verify-fix-scalar13-20261202'))
d=Path('kprog/results/verify-fix-20261202/vfscalar13')
phase=sys.argv[1]
before={x['run']+'-'+x['post']:x for x in csv.DictReader(open('kprog/results/verify-fix-20261202/vfsmall8/verdicts.tsv'),delimiter='\t') if x['entry']}
prior=Path('kprog/results/verify-fix-20261202/vfsmall13/programs.tsv')
if prior.is_file():
    for row in csv.DictReader(prior.open(),delimiter='\t'):
        if row['entry']:before[row['run']+'-'+row['post']]['status']=row['after_status']
if phase=='counts':
    out=['app\tbefore_accepted\tafter_accepted\tprograms']
    for app in dict.fromkeys(v['app'] for v in before.values()):
        keys=[k for k,v in before.items() if v['app']==app]
        out.append('\t'.join(map(str,[app,sum(before[k]['status']=='accepted' for k in keys),sum(json.loads((r/'verdicts'/(k+'.json')).read_text())['status']=='accepted' for k in keys),len(keys)])))
    (d/'counts.tsv').write_text('\n'.join(out)+'\n')
else:
    rows=[l.split('\t') for l in (r/(phase+'.tsv')).read_text().splitlines() if l.split('\t')[3]]
    vs=[json.loads((r/'verdicts'/(x[0]+'-'+x[2]+'.json')).read_text()) for x in rows]
    (r/(phase+'-verdicts.json')).write_text(json.dumps(vs,indent=2)+'\n')
    for v in vs:print(v['entry'],v['status'],flush=True)
    if phase=='affected':assert all(v['status']=='accepted' for v in vs),'Affected programs retain a refusal'
    assert not [v['key'] for v in vs if before[v['key']]['status']=='accepted' and v['status']!='accepted']
