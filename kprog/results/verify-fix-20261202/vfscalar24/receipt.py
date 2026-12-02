"""Keep per-program source identity, verdicts and changes for this census."""
from pathlib import Path
import csv,gzip,json,shutil,sys
D=Path('kprog/results/verify-fix-20261202/vfscalar24')
R=Path('/workspaces/kprog-raw/verify-fix-scalar24-20261202')
B=Path('kprog/results/verify-fix-20261202/vfsmall17/rotate/programs.tsv')
base={x['run']+'-'+x['post']:x for x in csv.DictReader(B.open(),delimiter='\t') if x['entry']}
old={x['run']+'-'+x['post']:x for x in csv.DictReader(Path('kprog/results/verify-fix-20261202/vfscalar21/programs.tsv').open(),delimiter='\t')}
rows=[]
for line in (R/'requests.tsv').read_text().splitlines():
 a=line.split('\t')
 if not a[3]:continue
 key=a[0]+'-'+a[2];gp=R/'gen'/key/'gen.json';vp=R/'verdicts'/(key+'.json')
 g=json.loads(gp.read_text()) if gp.exists() else {}
 v=json.loads(vp.read_text()) if vp.exists() else {}
 status=v.get('status','generation-error' if g.get('status')=='error' else 'pending')
 error=v.get('error',g.get('error',''))
 log=R/'verdicts'/(key+'.log.gz')
 if status=='refused' and log.exists():
  lines=gzip.open(log,'rt').read().split('--- stderr\n',1)[-1].splitlines()
  tail=[s for s in lines if s.strip() and not s.startswith(('verification time ','stack depth ','processed ','Looks like','cur state:','old state:'))]
  error=tail[-1] if tail else error
 before=base[key]['after_status']
 introduced=''
 if before=='accepted' and status not in ('accepted','pending'):
  earlier=old.get(key,{})
  if earlier.get('after_status') not in ('accepted','pending',None):introduced=earlier.get('generator_commit','e38ac0620c')
  else:introduced='undetermined; first observed at '+g.get('source_commit','')
 rows.append(dict(key=key,run=a[0],app=a[1],post=a[2],entry=a[3],before_status=before,status=status,error=error,
  source_commit=g.get('source_commit',''),source_diff=g.get('source_diff',''),compiler_sha256=g.get('compiler_sha256',''),
  introduced_commit=introduced,generation=str(gp),verdict=str(vp) if vp.exists() else ''))
assert len(rows)==388
counts=[]
for app in ('otel','tracee','tetragon','bcc','cilium','katran'):
 a=[x for x in rows if x['app']==app]
 counts.append(dict(app=app,before_accepted=sum(x['before_status']=='accepted' for x in a),accepted=sum(x['status']=='accepted' for x in a),
  programs=len(a),refused=sum(x['status']=='refused' for x in a),generation_error=sum(x['status']=='generation-error' for x in a),pending=sum(x['status']=='pending' for x in a)))
if '--partial' in sys.argv:
 print(json.dumps(counts));print('generated',sum((R/'gen'/x['key']/'gen.json').exists() for x in rows));sys.exit()
assert all(x['status']!='pending' for x in rows)
T=D/'census';T.mkdir(exist_ok=True)
for name,data in [('programs.tsv',rows),('counts.tsv',counts)]:
 with (T/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(data)
lost=[x for x in rows if x['before_status']=='accepted' and x['status']!='accepted']
(T/'lost.json').write_text(json.dumps(lost,indent=2)+'\n')
for name in ('start-commit.txt','verify-commit.txt','generation.log','census.log','exit-code.txt','ended.txt'):
 if (R/name).exists():shutil.copyfile(R/name,T/name)
logs=T/'logs';logs.mkdir(exist_ok=True)
for x in rows:
 key=x['key']
 for p in [R/'gen'/key/'gen.json',R/'verdicts'/(key+'.json'),R/'verdicts'/(key+'.log.gz')]:
  if p.exists():shutil.copyfile(p,logs/(key+'-gen.json' if p.name=='gen.json' else p.name))
(T/'README.md').write_text('# X86 per-program census\n\nRun: '+str(R)+'. Baseline: vfsmall17/rotate, 96 accepted of 388. Each gen.json records its source revision. Each newly generated program is loaded once with the stock verifier.\n\nVerification tool: '+(R/'verify-commit.txt').read_text().strip()+'.\n')
print((T/'counts.tsv').read_text());print('acceptance losses',len(lost))
for x in lost:print(x['app'],x['entry'],x['introduced_commit'],x['error'])
