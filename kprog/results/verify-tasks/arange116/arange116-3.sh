# host: spark1
#!/bin/bash
set -eu
cd /home/yunwei37/kprog-verify/arange115
cat > recover.py <<'RECOVERY_PY'
from pathlib import Path
import hashlib,json,tarfile,urllib.request,os
R=Path('/home/yunwei37/kprog-verify/arange115');W=Path('/home/yunwei37/kprog-arm64');WS=R/'ws'
key='arm64_qemu_corpus_19700101_000003_665543-post-3JT6pR'
manifest=json.loads((WS/'kprog-raw/arange113/arange113-001-identity.json').read_text())
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1048576):h.update(b)
 return h.hexdigest()
for name,expected in manifest['files'].items():assert digest(WS/name)==expected,name
assert 'DIAGNOSTIC_STATUS:0' in (R/'guest.log').read_text(errors='replace')
identity=dict(diagnostic=True,indexed_verdict_unchanged=True,source_commit='9fc9765c33ca89d2139013baddb64037c1319e9e',request=key,log_level=6,capacity=1073741823,Image_sha256=digest(W/'Image'),verify_b_sha256=digest(WS/'kprog-raw/verify-arm64-20261202/bin/verify-b'),log_bytes=(R/'full-state.log').stat().st_size,input_archive_sha256=digest(R/'arange113-001-input.tar.gz'),verified_members=len(manifest['files']),B_sha256=manifest['files']['kprog-raw/arange113/gen/'+key+'/trusted_arm64.bpf.o'])
(R/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
archive=R/'arange115-diagnostic-result.tar.gz'
with tarfile.open(archive,'w:gz') as t:
 for f in [R/'full-state.log.gz',R/'identity.json',R/'guest.log',*(R/'diagnostic').iterdir()]:t.add(f,arcname=f.name,recursive=False)
with archive.open('rb') as f:
 req=urllib.request.Request('http://10.42.1.21:19715/'+archive.name,data=f.read(),method='POST');assert urllib.request.urlopen(req,timeout=300).status==200
(R/'done').write_text('uploaded\n')
print('recovered upload',identity['log_bytes'],flush=True)
RECOVERY_PY
setsid nohup python3 recover.py > recovery.log 2>&1 < /dev/null &
echo recovery_pid=$!
