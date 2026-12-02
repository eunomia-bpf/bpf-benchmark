"""Check newly generated per-program verdicts against retained acceptance."""
from pathlib import Path
import csv,json,os,sys
r=Path(os.environ['R'])
phase=sys.argv[1]
base={x['run']+'-'+x['post']:x for x in csv.DictReader(open('kprog/results/verify-fix-20261202/vfsmall8/verdicts.tsv'),delimiter='\t') if x['entry']}
for x in csv.DictReader(open('kprog/results/verify-fix-20261202/vfsmall13/programs.tsv'),delimiter='\t'):
    if x['entry']:base[x['run']+'-'+x['post']]['status']=x['after_status']
rows=[x.split('\t') for x in (r/(phase+'.tsv')).read_text().splitlines() if x.split('\t')[3]]
out=[]
for x in rows:
    key=x[0]+'-'+x[2]
    g=json.loads((r/'gen'/key/'gen.json').read_text())
    p=r/'verdicts'/(key+'.json')
    v=json.loads(p.read_text()) if p.exists() else dict(key=key,app=x[1],entry=x[3],status='generation-error',error=g['error'])
    out.append(dict(**v,before_status=base[key]['status']))
(r/(phase+'-verdicts.json')).write_text(json.dumps(out,indent=2)+'\n')
for x in out:
    if phase=='affected' or x['status']!=x['before_status']:
        print(x['entry'],x['before_status'],x['status'],flush=True)
assert not [x for x in out if x['before_status']=='accepted' and x['status']!='accepted'],'Earlier acceptance changed'
if phase=='affected':assert all(x['status']=='accepted' for x in out),'Affected programs retain a refusal'
if phase=='requests':
    with (r/'counts.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['app','before_accepted','after_accepted','programs'])
        for app in ('otel','tracee','tetragon','bcc','cilium','katran'):
            vs=[x for x in out if x['app']==app]
            w.writerow([app,sum(x['before_status']=='accepted' for x in vs),sum(x['status']=='accepted' for x in vs),len(vs)])
