from pathlib import Path
import hashlib,json,subprocess,datetime
R=Path('/workspaces/kprog-raw/xcensus21');W=Path('/var/tmp/kprog-worktrees/kprog-xcensus21');rows=[l.split('\t') for l in (R/'requests.tsv').read_text().splitlines()];out={}
for r in rows:
 for p in r[4:6]:
  if p not in out:out[p]=dict(sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest(),bytes=Path(p).stat().st_size)
(R/'input-sha256.json').write_text(json.dumps(out,indent=2));print('hashed native and metadata inputs',len(out),flush=True)
