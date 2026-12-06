from pathlib import Path
import json,tarfile,hashlib,subprocess
R=Path('/workspaces/kprog-raw/atetframe139/round2');G=Path('/workspaces/kprog-raw/atetframe139/gen2');phase='atetframe139-002';archive=R/(phase+'-result.tar.gz');assert archive.exists(),'result archive not yet present'
out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
with tarfile.open(archive) as t:
 for m in t:
  assert m.isfile() and not m.name.startswith('/') and '..' not in Path(m.name).parts
  (out/m.name).write_bytes(t.extractfile(m).read())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
identity=json.loads((out/(phase+'-spark-identity.json')).read_text());local=json.loads((R/(phase+'-identity.json')).read_text())
assert identity['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'))
assert identity['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
assert identity['verified_members']==len(local['files'])
assert identity['verify_b_sha256']==local['files']['kprog-raw/verify-arm64-20261202/bin/verify-b']
for name,h in identity['files'].items():assert sha(out/name)==h
records=[]
for key in identity['keys']:
 p=out/(key+'.json');v=json.loads(p.read_text());assert v['status'] in ('accepted','refused'),v
 post='post-'+key.rsplit('post-',1)[1];obj=G/key/'trusted_arm64.bpf.o';ctx=R/(post+'.context.json');log=p.with_suffix('.log.gz')
 cmd=['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',str(obj),str(ctx),v['status'],str(log),'atetframe139']
 q=subprocess.run(cmd,stdin=subprocess.DEVNULL,capture_output=True,text=True);assert q.returncode==0,q.stderr+q.stdout
 v.update(B=str(obj),context=str(ctx),log=str(log),index=json.loads(q.stdout));records.append(v)
(R/'load-results.json').write_text(json.dumps(records,indent=2)+'\n')
for v in records:
 s=subprocess.check_output(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',v['log']],stdin=subprocess.DEVNULL,text=True)
 (R/(Path(v['context']).stem+'.vlog.txt')).write_text(s)
print('Collected and indexed',len(records),'verdicts')
