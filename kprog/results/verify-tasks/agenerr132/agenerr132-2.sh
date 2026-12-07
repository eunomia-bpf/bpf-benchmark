# host: spark1
set -eu
python3 - <<'PY2'
from pathlib import Path
import json,hashlib,tarfile,urllib.request
D=Path('/home/yunwei37/kprog-verify/agenerr130'); W=Path('/home/yunwei37/kprog-arm64'); WS=D/'ws'
phase='agenerr130-000'; prefix='kprog-raw/agenerr130'; archive=D/(phase+'-result.tar.gz')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if not archive.exists():
 logpath=D/(phase+'-guest.log'); assert 'AGENERR_GUEST_STATUS:0' in logpath.read_text(errors='replace')
 manifest=json.loads((WS/prefix/(phase+'-identity.json')).read_text())
 for name,h in manifest['files'].items():assert sha(WS/name)==h,name
 results=WS/prefix/(phase+'-verdicts')
 for key in manifest['keys']:
  p=results/(key+'.json');v=json.loads(p.read_text());assert v['status'] in ('accepted','refused','load-error')
  assert (results/(key+'.log.gz')).is_file();print('retained load',key,v['status'])
 ident=dict(host=__import__('socket').gethostname(),image_sha256=sha(W/'Image'),native_link_sha256=sha(W/'root/usr/local/bin/native-link'),verify_guest_sha256=sha(WS/'repository/kprog/verify/verify_guest.py'),verify_b_sha256=sha(WS/'kprog-raw/verify-arm64-20261202/bin/verify-b'),input_archive_sha256=sha(D/(phase+'-input.tar.gz')),verified_members=len(manifest['files']),phase=phase,keys=manifest['keys'],files={v.name:sha(v) for v in results.iterdir()})
 identity=D/(phase+'-spark-identity.json');identity.write_text(json.dumps(ident,indent=2)+'\n')
 with tarfile.open(str(archive)+'.tmp','w:gz') as t:
  for v in sorted(results.iterdir()):t.add(v,arcname=v.name,recursive=False)
  for v in [logpath,identity]:t.add(v,arcname=v.name,recursive=False)
 Path(str(archive)+'.tmp').rename(archive)
req=urllib.request.Request('http://10.42.1.20:37489/'+archive.name,data=archive.read_bytes(),method='POST')
try:
 with urllib.request.urlopen(req,timeout=120) as response:print('recovered archive upload',response.status,'bytes',archive.stat().st_size)
except urllib.error.HTTPError as e:
 if e.code==409:print('archive already present on Workspace')
 else:raise
PY2
