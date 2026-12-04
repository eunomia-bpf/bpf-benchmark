from pathlib import Path
import json,subprocess,hashlib,tarfile,csv,os
R=Path('/workspaces/kprog-raw/copyhelper/round4')
phase=__import__('sys').argv[1]
url='http://100.75.68.65:18873/round4-'+phase+'-result.tar.gz'
subprocess.run(['curl','-fsS','--connect-timeout','10','--max-time','60',url,'-o',str(R/(phase+'-result.tar.gz'))],stdin=subprocess.DEVNULL,check=True)
with tarfile.open(R/(phase+'-result.tar.gz')) as t:
 for m in t.getmembers():
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
  p=R/m.name;p.parent.mkdir(exist_ok=True)
  data=t.extractfile(m).read()
  if p.exists():assert p.read_bytes()==data,('changed retained receipt',p)
  else:
   p.write_bytes(data);os.utime(p,(m.mtime,m.mtime))
identity=json.loads((R/(phase+'-identity.json')).read_text());added=0
for x in identity['records']:
 if x['mode']!='first-changed-B-load':continue
 key=Path(x['B']).parent.name;p=R/'tag-verdicts'/(key+'.json');rec=json.loads(p.read_text())
 if rec['status'] in ('accepted','refused'):
  q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',x['B'],x['context'],rec['status'],str(p).replace('.json','.log.gz'),'copyhelper'],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);added+=json.loads(q.stdout)['added']
 x.update(status=rec['status'],log=str(p).replace('.json','.log.gz'))
for x in identity['records']:
 if x['mode']!='same-batch-alias':continue
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','lookup',x['B'],x['context']],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True)
 v=json.loads(p.stdout);x.update(status=v['verdict'],log=v['log'],reuse_index=v)
(R/(phase+'-identity.json')).write_text(json.dumps(identity,indent=2)+'\n')
logs=[x['log'] for x in identity['records'] if x.get('log')]
if logs:
 with (R/(phase+'-vlog.tsv')).open('w') as f:subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',*logs],stdin=subprocess.DEVNULL,stdout=f,check=True)
 print((R/(phase+'-vlog.tsv')).read_text(),end='')
print('new shared-index records',added)
