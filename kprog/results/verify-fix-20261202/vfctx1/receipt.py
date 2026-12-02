"""Keep comparison verdicts, each new-B load, and per-application counts."""
from pathlib import Path
import csv,gzip,json,sys,subprocess,tarfile,shutil
D=Path(__file__).parent;V=Path('/workspaces/kprog-raw/verify-fix-ctx1-20261202');phase=sys.argv[1]
if phase=='baseline':
 source=Path('kprog/results/verify-fix-20261202/vfsmall17/rotate/programs.tsv')
 base={r['run']+'-'+r['post']:dict(r,status=r['after_status'],receipt=str(source)) for r in csv.DictReader(source.open(),delimiter='\t') if r['entry']}
 source=Path('kprog/results/verify-fix-20261202/vfscalar21/programs.tsv')
 for r in csv.DictReader(source.open(),delimiter='\t'):
  if r['after_status']!='pending':base[r['run']+'-'+r['post']].update(r,status=r['after_status'],receipt=str(source))
 source=Path('kprog/results/verify-fix-20261202/vfsmall20/programs.json')
 if source.exists():
  for r in json.loads(source.read_text()):base[r['key']].update(status=r['status'],receipt=str(source))
 assert len(base)==388
 (V/'baseline.json').write_text(json.dumps(base,indent=2)+'\n')
 rows=[r for r in Path('/workspaces/kprog-raw/verify-separate-20261201/requests.tsv').read_text().splitlines(True) if r.split('\t')[3]]
 for name,rs in [('all',rows),('affected',[r for r in rows if r.split('\t')[3]=='inet_sock_set_state']),('application',[r for r in rows if r.split('\t')[1]=='bcc' and r.split('\t')[3]!='inet_sock_set_state']),('remaining',[r for r in rows if r.split('\t')[1]!='bcc'])]:
  (V/(name+'.tsv')).write_text(''.join(rs))
 sys.exit()
base=json.loads((V/'baseline.json').read_text())
def records(stage):
 out=[]
 for line in (V/(stage+'.tsv')).read_text().splitlines():
  r=line.split('\t');key=r[0]+'-'+r[2];p=V/'verdicts'/(key+'.json');gd=V/'gen'/key
  gen=json.loads((gd/'gen.json').read_text());prov=json.loads((gd/'provenance.json').read_text())
  rec=json.loads(p.read_text()) if p.exists() else dict(status='generation-error',error=gen['error'])
  log=V/'verdicts'/(key+'.log.gz');insn=''
  if log.exists() and rec['status']=='refused':
   lines=gzip.open(log,'rt').read().splitlines();tail=next((i for i,l in enumerate(lines) if l.startswith('verification time ')),len(lines))
   rec['error']=lines[tail-1] if tail else ''
   import re
   insn=next((l for l in reversed(lines[:tail-1]) if re.match(r'^\d+: \(',l)),'')
  out.append(dict(rec,key=key,app=r[1],entry=r[3],instruction=insn,before_status=base[key]['status'],
      generator_commit=prov['source_parent'],verification_tool=prov['verification_tool'],generation=str(gd/'gen.json'),verdict=str(p)))
 return out
if phase in ('affected','application','remaining'):
 out=records(phase);(V/(phase+'-verdicts.json')).write_text(json.dumps(out,indent=2)+'\n')
 for r in out:
  if phase=='affected' or r['status']!=r['before_status']:print(r['app'],r['entry'],r['before_status'],r['status'],r.get('error',''))
 lost=[r for r in out if r['before_status']=='accepted' and r['status']!='accepted']
 if phase!='remaining':assert not lost,'Prior application acceptance lost'
 if phase=='affected':
  assert all(r['status'] in ('accepted','refused') for r in out)
  assert not any('ctx' in r.get('error','').lower() for r in out),'Context representation still refused'
 sys.exit()
rows=sum((records(s) for s in ('affected','application','remaining') if (V/(s+'-verdicts.json')).exists()),[])
(D/'programs.json').write_text(json.dumps(rows,indent=2)+'\n');checked={r['key']:r for r in rows}
with (D/'counts.tsv').open('w') as f:
 f.write('app\tbefore_accepted\tafter_accepted\tchecked\tprograms\n')
 for app in ('otel','tracee','tetragon','bcc','cilium','katran'):
  keys=[k for k,r in base.items() if r['app']==app]
  f.write('%s\t%d\t%d\t%d\t%d\n'%(app,sum(base[k]['status']=='accepted' for k in keys),sum(checked[k]['status']=='accepted' for k in keys if k in checked),sum(k in checked for k in keys),len(keys)))
for name in ('baseline.json','source.txt','verification-tool.txt','applied.patch','production-commit.txt','projection-check.log'):
 if (V/name).exists():shutil.copyfile(V/name,D/name)
(D/'lost.json').write_text(json.dumps([r for r in rows if r['before_status']=='accepted' and r['status']!='accepted'],indent=2)+'\n')
with tarfile.open(D/'logs.tar.gz','w:gz') as tar:
 for r in rows:
  key=r['key']
  for p in [V/'gen'/key/n for n in ('gen.json','generation.log','cache.json','provenance.json')]+list((V/'verdicts').glob(key+'.*')):
   if p.is_file():tar.add(p,arcname=key+'/'+p.name)
print((D/'counts.tsv').read_text(),end='')
