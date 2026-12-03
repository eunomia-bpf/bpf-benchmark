from pathlib import Path
import hashlib,json,subprocess,tarfile,urllib.request
D=Path('/home/yunwei37/kprog-verify/acensus2/acensus21');WS=D/'ws';W=Path('/home/yunwei37/kprog-arm64')
results=WS/'kprog-raw/acensus2/acensus21/candidate-verdicts';log=D/'candidate-guest.log'
assert 'ALOOPEXIT_GUEST_STATUS:0' in log.read_text(errors='replace')
assert len(list(results.glob('*.json')))==2
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
identity=dict(host=subprocess.check_output(['hostname']).decode().strip(),image_sha256=sha(W/'Image'),native_link_sha256=sha(W/'root/usr/local/bin/native-link'),verification_tool_sha256=sha(WS/'repository/kprog/verify/verify_guest.py'),verify_b_sha256=sha(WS/'kprog-raw/verify-arm64-20261202/bin/verify-b'),phase='candidate',request_count=2,verdict_count=2,input_tar_sha256=sha(D/'candidate-input.tar.gz'),results={p.name:sha(p) for p in sorted(results.iterdir())})
(D/'candidate-spark-identity.json').write_text(json.dumps(identity,indent=2)+'\n')
with tarfile.open(D/'candidate-result.tar.gz','w:gz') as t:
 for v in sorted(results.iterdir()):t.add(v,arcname=v.name,recursive=False)
 for name in ['candidate-guest.log','candidate-spark-identity.json','worker.log','collect.py','transfer-audit.json','audit.py']:t.add(D/name,arcname=name,recursive=False)
data=(D/'candidate-result.tar.gz').read_bytes()
r=urllib.request.urlopen(urllib.request.Request('http://10.42.1.20:18942/acensus2/acensus21-result.tar.gz',data=data,method='POST'),timeout=120)
assert r.status==200
(D/'complete').write_text('0\n')
print(json.dumps(identity))
