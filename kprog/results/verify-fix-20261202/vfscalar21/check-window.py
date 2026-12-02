from pathlib import Path
import csv,json,os,shutil,sys
r=Path(os.environ['R']);phase=sys.argv[1]
base={x['run']+'-'+x['post']:x for x in csv.DictReader(open('kprog/results/verify-fix-20261202/vfscalar21/programs.tsv'),delimiter='\t')}
def records(stage):
    out=[]
    for line in (r/(stage+'.tsv')).read_text().splitlines():
        x=line.split('\t');key=x[0]+'-'+x[2]
        g=json.loads((r/'gen'/key/'gen.json').read_text())
        p=r/'verdicts'/(key+'.json')
        v=json.loads(p.read_text()) if p.exists() else dict(key=key,app=x[1],entry=x[3],status='generation-error',error=g['error'])
        out.append(dict(**v,before_status=base[key]['after_status']))
    return out
if phase=='package':
    d=Path('kprog/results/verify-fix-20261202/vfscalar21/helper-length');d.mkdir(exist_ok=True)
    out=records('affected')+records('application')
    (d/'verdicts.json').write_text(json.dumps(out,indent=2)+'\n')
    for name in ('source-commit.txt','verify-commit.txt','candidate-compiler-sha256.txt','candidate.patch'):
        shutil.copyfile(r/name,d/name)
    with (d/'counts.tsv').open('w') as f:
        f.write('app\tbefore_accepted\tafter_accepted\tprograms\n')
        f.write('otel\t%d\t%d\t%d\n'%(sum(x['before_status']=='accepted' for x in out),sum(x['status']=='accepted' for x in out),len(out)))
else:
    out=records(phase)
    for x in out:
        if phase=='affected' or x['status']!=x['before_status']:print(x['entry'],x['before_status'],x['status'])
    assert not [x for x in out if x['before_status']=='accepted' and x['status']!='accepted'],'Earlier application acceptance changed'
    if phase=='affected':assert all(x['status']=='accepted' for x in out),'Affected refusal remains'
