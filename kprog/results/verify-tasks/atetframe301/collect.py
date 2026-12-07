from pathlib import Path
import tarfile,subprocess,json,hashlib
R=Path('/workspaces/kprog-raw/atetframe301');A=R/'atetframe301-diagnostic-result.tar.gz';D=R/'diagnostic';D.mkdir(exist_ok=True)
assert A.exists(),'diagnostic archive pending'
with tarfile.open(A) as t:
 for m in t:
  assert m.isfile() and '/' not in m.name and m.name not in ('.','..')
  with t.extractfile(m) as src,(D/m.name).open('wb') as dst:
   import shutil;shutil.copyfileobj(src,dst)
identity=json.loads((D/'identity.json').read_text())
assert identity['diagnostic'] and identity['indexed_verdict_unchanged']
assert identity['source_commit']=='2dd8bc3f028f8affcc7f849010e90a53a7b0dc05'
assert identity['verify_b_sha256']==hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
with (R/'diagnostic-analysis.log').open('w') as f:subprocess.run(['python3',str(R/'analyze.py')],check=True,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
for p in D.glob('*.log.gz'):
 if p.name=='full-state.log.gz':continue
 q=subprocess.run(['python3','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py',str(p)],stdin=subprocess.DEVNULL,text=True,capture_output=True)
 (R/'diagnostic-vlog.txt').write_text(q.stdout+q.stderr)
(R/'complete.json').write_text(json.dumps(dict(diagnostic_collected=True,indexed_verdict_unchanged=True,archive_sha256=hashlib.sha256(A.read_bytes()).hexdigest(),summary=str(R/'diagnostic-summary.json')),indent=2)+'\n')
print('Diagnostic collected and analyzed; retained verdict unchanged.')
