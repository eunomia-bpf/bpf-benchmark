from pathlib import Path
import time,json,tarfile,hashlib,subprocess
R=Path('/workspaces/kprog-raw/aframe177');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');phase='aframe177-000';a=R/(phase+'-result.tar.gz')
while not a.exists():time.sleep(5)
out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
with tarfile.open(a) as t:
 for m in t:
  assert m.isfile() and Path(m.name).name==m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=json.loads((out/(phase+'-spark-identity.json')).read_text());local=json.loads((R/(phase+'-identity.json')).read_text())
assert ident['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'))
assert ident['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert ident['verified_members']==len(local['files'])
rec=json.loads((R/'records.json').read_text())
for n,h in ident['files'].items():assert sha(out/n)==h
for key,x in rec.items():
 assert ident['verify_b_sha256']==x['verify_b_sha256']
 v=json.loads((out/(key+'.json')).read_text());log=out/(key+'.log.gz')
 p=subprocess.run(['python3',str(T/'vlog.py'),str(log)],capture_output=True,text=True,stdin=subprocess.DEVNULL);(out/(key+'.vlog.txt')).write_text(p.stdout+p.stderr)
 x.update(status=v['status'],log=str(log),guest_result=v)
 if v['status'] in ('accepted','refused'):
  p=subprocess.run(['python3',str(T/'vindex.py'),'add',x['B'],x['context'],v['status'],str(log),'aframe174'],capture_output=True,text=True,stdin=subprocess.DEVNULL)
  (R/'index-add.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stdout+p.stderr
  x.update(index=json.loads(p.stdout),mode='first-actual-load-under-existing-claim')
 else:x.update(mode='pre-verdict-error-existing-claim-retained')
(R/'records.json').write_text(json.dumps(rec,indent=2)+'\n');(R/'driver.done').write_text('complete\n')
print('complete',[(k,x['status']) for k,x in rec.items()],flush=True)
