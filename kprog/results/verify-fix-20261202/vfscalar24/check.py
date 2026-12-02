"""Check and package one newly generated candidate without reloading retained B."""
from pathlib import Path
import csv,gzip,json,os,shutil,sys
D=Path('kprog/results/verify-fix-20261202/vfscalar24')
R=Path(os.environ['R']);case=os.environ['CASE'];stage=sys.argv[1]
base={x['key']:x for x in csv.DictReader((D/'census/programs.tsv').open(),delimiter='\t')}
rows=[]
for line in (R/(stage+'.tsv')).read_text().splitlines():
 a=line.split('\t');key=a[0]+'-'+a[2];g=json.loads((R/'gen'/key/'gen.json').read_text());vp=R/'verdicts'/(key+'.json')
 v=json.loads(vp.read_text()) if vp.exists() else dict(status='generation-error',error=g['error'])
 rows.append(dict(key=key,run=a[0],app=a[1],post=a[2],entry=a[3],before_status=base[key]['status'],status=v['status'],
  error=v.get('error',''),source_commit=g.get('source_commit',''),source_diff=g.get('source_diff','')))
lost=[x for x in rows if x['before_status']=='accepted' and x['status']!='accepted']
print(stage,'programs',len(rows),'accepted',sum(x['status']=='accepted' for x in rows),'lost',len(lost),flush=True)
T=D/case;T.mkdir(exist_ok=True)
(T/(stage+'-programs.json')).write_text(json.dumps(rows,indent=2)+'\n')
with (T/(stage+'-counts.tsv')).open('w') as f:
 f.write('app\tbefore_accepted\taccepted\tprograms\trefused\tgeneration_error\n')
 for app in dict.fromkeys(x['app'] for x in rows):
  a=[x for x in rows if x['app']==app]
  f.write('%s\t%d\t%d\t%d\t%d\t%d\n'%(app,sum(x['before_status']=='accepted' for x in a),sum(x['status']=='accepted' for x in a),len(a),sum(x['status']=='refused' for x in a),sum(x['status']=='generation-error' for x in a)))
for name in ('source-commit.txt','verify-commit.txt','candidate.patch','candidate-compiler-sha256.txt'):
 if (R/name).exists():shutil.copyfile(R/name,T/name)
logs=T/'logs';logs.mkdir(exist_ok=True)
for x in rows:
 key=x['key']
 for p in [R/'gen'/key/'gen.json',R/'verdicts'/(key+'.json'),R/'verdicts'/(key+'.log.gz')]:
  if p.exists():shutil.copyfile(p,logs/(key+'-gen.json' if p.name=='gen.json' else p.name))
assert not lost,repr(lost)
if stage=='affected':
 assert rows
 if case=='helper-length':assert all(x['status']=='accepted' for x in rows)
 else:assert all(x['status']!='generation-error' for x in rows)
