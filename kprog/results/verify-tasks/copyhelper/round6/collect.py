from pathlib import Path
import sys,json,subprocess,tarfile,collections
R=Path('/workspaces/kprog-raw/copyhelper/round6');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');phase=sys.argv[1]
with tarfile.open(R/(phase+'-result.tar.gz')) as t:
 for m in t.getmembers():
  if not m.isfile() or m.name.startswith('/') or '..' in Path(m.name).parts:raise ValueError(m.name)
  p=R/m.name;p.parent.mkdir(exist_ok=True,parents=True);data=t.extractfile(m).read()
  if p.exists() and p.read_bytes()!=data:raise ValueError('changed retained '+str(p))
  p.write_bytes(data)
records=json.loads((R/'comparisons.json').read_text())
for x in records:
 if x['status']!='claimed-for-first-load':continue
 p=R/'verdicts'/(x['request']+'.json')
 if not p.exists():continue
 v=json.loads(p.read_text());log=R/'verdicts'/(x['request']+'.log.gz')
 x.update(status=v['status'],log=str(log),mode='first-changed-B-load')
 if v['status'] in ('accepted','refused'):
  z=subprocess.run(['python3',str(T/'vindex.py'),'add',x['B'],x['context'],v['status'],str(log),'copyhelper6'],stdin=subprocess.DEVNULL,check=True,text=True,capture_output=True)
  x['index_added']=json.loads(z.stdout)['added']
for x in records:
 if x['status']!='pending-first-load':continue
 z=subprocess.run(['python3',str(T/'vindex.py'),'lookup',x['B'],x['context']],stdin=subprocess.DEVNULL,capture_output=True,text=True)
 if z.returncode==0:
  v=json.loads(z.stdout);x.update(status=v['verdict'],log=v['log'],mode='retained-after-alias-load')
 elif z.returncode!=1:raise RuntimeError(z.stdout+z.stderr)
(R/'comparisons.json').write_text(json.dumps(records,indent=2)+'\n')
logs=list(dict.fromkeys(x['log'] for x in records if x.get('log')))
with (R/'vlog.tsv').open('w') as f:
 subprocess.run(['python3',str(T/'vlog.py'),*logs],stdout=f,check=True,stdin=subprocess.DEVNULL)
print(dict(collections.Counter(x['status'] for x in records)))
print((R/'vlog.tsv').read_text(),end='')
