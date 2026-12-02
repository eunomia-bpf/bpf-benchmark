"""Package the completed predecessor census or the helper-argument trial."""
from pathlib import Path
import csv,gzip,json,os,shutil,subprocess,sys
D=Path('kprog/results/verify-fix-20261202/vfscalar22')
phase=sys.argv[1]
if phase=='baseline':
    source=Path('kprog/results/verify-fix-20261202/vfscalar21')
    rows=list(csv.DictReader((source/'programs.tsv').open(),delimiter='\t'))
    assert len(rows)==388 and all(x['after_status']!='pending' for x in rows)
    target=D/'baseline';target.mkdir(exist_ok=True)
    for name in ('programs.tsv','counts.tsv','lost.json','verdicts.json'):
        shutil.copyfile(source/name,target/name)
    subprocess.run(['git','log','-1','--format=%H','--','kprog/verify'],stdout=(target/'verification-tool.txt').open('w'),check=True)
    lost=json.loads((target/'lost.json').read_text())
    lines=['# Completed scalar-push regression census','',
           'The baseline has 96 accepted programs. Each retained verdict is reused once in this census.',
           'The program table records the committed generator per input and its equality to e38ac0620c.', '',
           'Programs previously accepted and now refused or failing generation:', '']
    for x in lost:
        lines.append('- '+x['app']+' '+x['entry']+' ('+x['run']+'/'+x['post']+'): '+x['after_status'])
    (target/'README.md').write_text('\n'.join(lines)+'\n')
    print((target/'counts.tsv').read_text(),end='');print('lost',len(lost));sys.exit()
R=Path(os.environ['R'])
if os.environ.get('CASE')=='frame':
    previous=json.loads((D/'helper-length/programs.json').read_text())
    assert len(previous)==388
    base={x['key']:dict(after_status=x['status']) for x in previous}
else:
    base={x['run']+'-'+x['post']:x for x in csv.DictReader((D/'baseline/programs.tsv').open(),delimiter='\t')}
def records(stage):
    out=[]
    for line in (R/(stage+'.tsv')).read_text().splitlines():
        a=line.split('\t');key=a[0]+'-'+a[2]
        g=json.loads((R/'gen'/key/'gen.json').read_text())
        p=R/'verdicts'/(key+'.json')
        v=json.loads(p.read_text()) if p.exists() else dict(key=key,app=a[1],entry=a[3],status='generation-error',error=g['error'])
        out.append(dict(**v,run=a[0],post=a[2],before_status=base[key]['after_status']))
    return out
if phase in ('affected','application','remaining'):
    out=records(phase)
    lost=[x for x in out if x['before_status']=='accepted' and x['status']!='accepted']
    for x in out:
        if phase=='affected' or x['status']!=x['before_status']:print(x['entry'],x['before_status'],x['status'])
    (R/(phase+'-changes.json')).write_text(json.dumps([x for x in out if x['status']!=x['before_status']],indent=2)+'\n')
    assert not lost,'Previously accepted application programs changed: '+repr(lost)
    if phase=='affected':assert all(x['status']=='accepted' for x in out),'Affected refusal remains'
else:
    stages=['affected','application']+(['remaining'] if phase=='package-all' else [])
    out=sum((records(s) for s in stages),[])
    target=D/os.environ.get('CASE','helper-length');target.mkdir(exist_ok=True)
    (target/'programs.json').write_text(json.dumps(out,indent=2)+'\n')
    with (target/'counts.tsv').open('w') as f:
        f.write('app\tbefore_accepted\tafter_accepted\tprograms\trefused\tgeneration_error\n')
        for app in dict.fromkeys(x['app'] for x in out):
            a=[x for x in out if x['app']==app]
            f.write('%s\t%d\t%d\t%d\t%d\t%d\n'%(app,sum(x['before_status']=='accepted' for x in a),sum(x['status']=='accepted' for x in a),len(a),sum(x['status']=='refused' for x in a),sum(x['status']=='generation-error' for x in a)))
    for name in ('source-commit.txt','verify-commit.txt','candidate-compiler-sha256.txt','candidate.patch'):
        shutil.copyfile(R/name,target/name)
    logs=target/'logs';logs.mkdir(exist_ok=True)
    for x in out:
        key=x['key']
        for p in [R/'verdicts'/(key+'.json'),R/'verdicts'/(key+'.log.gz'),R/'gen'/key/'gen.json']:
            if p.is_file():shutil.copyfile(p,logs/((key+'-gen.json') if p.name=='gen.json' else p.name))
    print((target/'counts.tsv').read_text(),end='')
