"""Record every requested program against the 96-program census."""
from pathlib import Path
import csv,json,sys
r=Path('/workspaces/kprog-raw/verify-fix-scalar20-context-20261202')
d=Path('kprog/results/verify-fix-20261202/vfscalar21')
baseline=Path('kprog/results/verify-fix-20261202/vfsmall17/rotate/programs.tsv')
base={x['run']+'-'+x['post']:x for x in csv.DictReader(baseline.open(),delimiter='\t') if x['entry']}
rows=[x.split('\t') for x in (r/'requests.tsv').read_text().splitlines() if x.split('\t')[3]]
out=[]
for row in rows:
    key=row[0]+'-'+row[2];p=r/'verdicts'/(key+'.json');gp=r/'gen'/key/'gen.json'
    g=json.loads(gp.read_text()) if gp.exists() else {}
    v=json.loads(p.read_text()) if p.exists() else {}
    status=v.get('status','generation-error' if g.get('status')=='error' else 'pending')
    out.append(dict(run=row[0],app=row[1],post=row[2],entry=row[3],
        before_status=base[key]['after_status'],after_status=status,
        error=g.get('error','') if not v else v.get('error',''),
        generator_commit=g.get('generator_commit','e38ac0620c') if g else '',
        generator_matches=g.get('generator_matches','e38ac0620c') if g else '',
        generation=str(gp),verdict=str(p) if p.exists() else '-'))
with (d/'programs.tsv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(out)
counts=[]
for app in ('otel','tracee','tetragon','bcc','cilium','katran'):
    vs=[x for x in out if x['app']==app]
    counts.append(dict(app=app,before_accepted=sum(x['before_status']=='accepted' for x in vs),
        after_accepted=sum(x['after_status']=='accepted' for x in vs),programs=len(vs),
        refused=sum(x['after_status']=='refused' for x in vs),
        generation_error=sum(x['after_status']=='generation-error' for x in vs),
        pending=sum(x['after_status']=='pending' for x in vs)))
with (d/'counts.tsv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(counts[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(counts)
(d/'verdicts.json').write_text(json.dumps(out,indent=2)+'\n')
lost=[x for x in out if x['before_status']=='accepted' and x['after_status'] not in ('accepted','pending')]
(d/'lost.json').write_text(json.dumps(lost,indent=2)+'\n')
print((d/'counts.tsv').read_text(),end='')
print('programs',len(out),'earlier acceptance changes',len(lost))
assert len(out)==388
if '--partial' not in sys.argv:assert not any(x['after_status']=='pending' for x in out)
