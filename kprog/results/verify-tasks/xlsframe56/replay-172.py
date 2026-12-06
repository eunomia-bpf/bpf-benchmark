"""Replay the fifth finished residual against the snapshotted union."""
from pathlib import Path
import hashlib,json,subprocess,sys
raw=Path('/workspaces/kprog-raw/xlsframe56');base=Path('/workspaces/repository/kprog/results/verify-tasks')
p=Path('/workspaces/kprog-raw/xlsframe55/residual--172.json');blob=p.read_bytes();data=json.loads(blob)
assert data['candidates'][0]['status']=='open refinement iteration limit'
(raw/p.name).write_bytes(blob)
m=json.loads((raw/'input-manifest.json').read_text());m[p.name]=dict(path=str(p),sha256=hashlib.sha256(blob).hexdigest());(raw/'input-manifest.json').write_text(json.dumps(m,indent=2)+'\n')
source='/var/tmp/kprog-tmp/xlsframe51/ir.json'
subprocess.run([sys.executable,str(base/'xlsframe52/replay-certificates.py'),'--source',source,'--components',str(raw/'cfg-components.json'),'--known-checker',str(base/'xlsframe51/check-certificates.py'),'--evidence',str(raw/'union-seed.json'),str(raw/p.name),'--output',str(raw/'final-union-replay.json')],stdin=subprocess.DEVNULL,check=True)
subprocess.run([sys.executable,str(raw/'inspect-routes.py'),'--source',source,'--input',str(raw/p.name),'--replay',str(raw/'final-union-replay.json'),'--output',str(raw/('routes-'+p.name))],stdin=subprocess.DEVNULL,check=True)
