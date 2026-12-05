from pathlib import Path
import json,tarfile,subprocess,hashlib
r=Path('/workspaces/kprog-raw/achain16');sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
for mode in ['achain16']:
 rec=json.loads((r/(mode+'-record.json')).read_text());phase=rec['phase'];a=r/(phase+'-result.tar.gz')
 if not a.exists():print(mode,'pending');continue
 if rec.get('status') in ('accepted','refused'):print(mode,'already collected',rec['status']);continue
 out=r/'results'/phase;out.mkdir(parents=True,exist_ok=True)
 with tarfile.open(a) as t:
  for m in t:
   assert m.isfile() and '/' not in m.name
   (out/m.name).write_bytes(t.extractfile(m).read())
 ident=json.loads((out/(phase+'-spark-identity.json')).read_text())
 assert ident['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265'
 assert ident['input_archive_sha256']==sha(r/(phase+'-input.tar.gz'))
 assert ident['verify_b_sha256']==sha('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
 for n,h in ident['files'].items():assert sha(out/n)==h
 v=json.loads((out/(rec['request']+'.json')).read_text());log=out/(rec['request']+'.log.gz')
 if v['status'] not in ('accepted','refused'):print(mode,v['status'],v);continue
 p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',rec['B'],rec['context'],v['status'],str(log),'achain16'],capture_output=True,text=True)
 assert p.returncode==0,p.stdout+p.stderr
 rec.update(status=v['status'],log=str(log),index=json.loads(p.stdout),verdict=v)
 (r/(mode+'-record.json')).write_text(json.dumps(rec,indent=2)+'\n')
 print(mode,v['status'])
