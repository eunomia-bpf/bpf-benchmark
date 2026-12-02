"""Record stock-checker verdicts of the large-frame compilation candidate."""
from pathlib import Path
import csv,gzip,json,os,shutil,sys,tarfile
D=Path(__file__).parent;R=Path('/workspaces/kprog-raw/verify-fix-scalar23-event-20261202')
phase=sys.argv[1]
if phase=='prepare':
 source=Path('kprog/results/verify-fix-20261202/vfscalar22/helper-length/programs.json')
 rows=json.loads(source.read_text());assert len(rows)==388
 base={x['key']:x for x in rows}
 p=Path('kprog/results/verify-fix-20261202/vfsmall20/programs.json')
 if p.exists():
  for row in json.loads(p.read_text()):base[row['key']]=row
 (R/'baseline.json').write_text(json.dumps(list(base.values()),indent=2)+'\n')
 requests=[r for r in Path('/workspaces/kprog-raw/verify-separate-20261201/requests.tsv').read_text().splitlines(True) if r.split('\t')[3]]
 for name,rows in [('application',[r for r in requests if r.split('\t')[1]=='tetragon']),('remaining',[r for r in requests if r.split('\t')[1]!='tetragon'])]:
  (R/(name+'.tsv')).write_text(''.join(rows))
 sys.exit()
base={r['key']:r for r in json.loads((R/'baseline.json').read_text())}
def records(stage):
 out=[]
 for line in (R/(stage+'.tsv')).read_text().splitlines():
  a=line.split('\t');key=a[0]+'-'+a[2];g=json.loads((R/'gen'/key/'gen.json').read_text());p=R/'verdicts'/(key+'.json')
  assert p.exists() or g['status']=='error','Missing stock-checker verdict: '+key
  v=json.loads(p.read_text()) if p.exists() else dict(status='generation-error',error=g.get('error',''))
  log=R/'verdicts'/(key+'.log.gz')
  if log.exists() and v['status']=='refused':
   lines=gzip.open(log,'rt').read().splitlines();n=next((i for i,l in enumerate(lines) if l.startswith('verification time ')),len(lines))
   if n:v['error']=lines[n-1]
  out.append(dict(v,key=key,app=a[1],entry=a[3],before_status=base[key]['status'],generator_commit=g.get('generator_commit'),generator_patch_sha256=g.get('generator_patch_sha256'),verify_commit=(R/(stage+'-verify-commit.txt')).read_text().strip()))
 return out
if phase in ('application','remaining'):
 out=records(phase);(R/(phase+'-programs.json')).write_text(json.dumps(out,indent=2)+'\n')
 for r in out:
  if r['entry']=='event_execve' or r['before_status']!=r['status']:print(r['app'],r['entry'],r['before_status'],r['status'],r.get('error',''))
 assert not [r for r in out if r['before_status']=='accepted' and r['status']!='accepted'],'Prior acceptance lost'
 if phase=='application':assert all(r['status']!='generation-error' for r in out if r['entry']=='event_execve'),'Affected generation error remains'
else:
 target=D/'event';target.mkdir(exist_ok=True)
 out=sum((records(s) for s in ('application','remaining') if (R/(s+'-programs.json')).exists()),[])
 (target/'programs.json').write_text(json.dumps(out,indent=2)+'\n')
 with (target/'counts.tsv').open('w') as f:
  f.write('app\tbefore_accepted\tafter_accepted\tchecked\ttotal\trefused\tgeneration_error\n')
  for app in ('otel','tracee','tetragon','bcc','cilium','katran'):
   a=[r for r in out if r['app']==app];b=[r for r in base.values() if r['app']==app]
   f.write('%s\t%d\t%d\t%d\t%d\t%d\t%d\n'%(app,sum(x['status']=='accepted' for x in b),sum(x['status']=='accepted' for x in a),len(a),len(b),sum(x['status']=='refused' for x in a),sum(x['status']=='generation-error' for x in a)))
 for name in ('source-commit.txt','verify-commit.txt','candidate.patch','production-commit.txt','baseline.json','application-verify-commit.txt','remaining-verify-commit.txt'):
  if (R/name).exists():shutil.copyfile(R/name,target/name)
 with tarfile.open(target/'logs.tar.gz','w:gz') as tar:
  for row in out:
   key=row['key']
   for p in [R/'gen'/key/n for n in ('gen.json','generation.log','cache.json')]+list((R/'verdicts').glob(key+'.*')):
    if p.is_file():tar.add(p,arcname=key+'/'+p.name)
 print((target/'counts.tsv').read_text(),end='')
