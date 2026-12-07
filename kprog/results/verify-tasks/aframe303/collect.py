from pathlib import Path
import json,subprocess,hashlib,tarfile
R=Path('/workspaces/kprog-raw/aframe303');phase='aframe303-000';out=R/'results'/phase;out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with tarfile.open(R/(phase+'-result.tar.gz')) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name
  (out/m.name).write_bytes(t.extractfile(m).read())
ident=json.loads((out/(phase+'-spark-identity.json')).read_text());local=json.loads((R/(phase+'-identity.json')).read_text());assert ident['input_archive_sha256']==sha(R/(phase+'-input.tar.gz'));assert ident['image_sha256']=='0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265';assert ident['verify_b_sha256']==sha('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b');assert ident['verify_guest_sha256']==local['verify_guest_sha256']
for n,h in ident['files'].items():assert sha(out/n)==h
key=local['keys'][0];v=json.loads((out/(key+'.json')).read_text());assert v['status'] in ('accepted','refused','load-error'),v;B=Path('/workspaces/kprog-raw/aframe302/generated')/key/'trusted_arm64.bpf.o';log=out/(key+'.log.gz')
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py','add',str(B),str(R/'context.json'),v['status'],str(log),'aframe303'],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);(R/'indexed-verdict.json').write_text(p.stdout);print(v['status'],flush=True)
p=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(log)],stdin=subprocess.DEVNULL,capture_output=True,text=True,check=True);(R/'vlog.txt').write_text(p.stdout);print(p.stdout[:1500])
