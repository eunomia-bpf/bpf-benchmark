"""Snapshot residual source routes and independently replay their union."""
from pathlib import Path
import hashlib,json,subprocess,sys
raw=Path('/workspaces/kprog-raw/xlsframe56')
repo=Path('/workspaces/repository')
source=Path('/var/tmp/kprog-tmp/xlsframe51/ir.json')
base=repo/'kprog/results/verify-tasks'
inputs={'seed.json':Path('/workspaces/kprog-raw/xlsframe55/final-union-seed.json'),
        'predecessor-checkpoint.json':Path('/workspaces/kprog-raw/xlsframe51/frontier-paths.json')}
for value in [-88,-80,-224,-192,-172]:
 p=Path(f'/workspaces/kprog-raw/xlsframe55/residual-{value}.json')
 if p.exists():inputs[f'residual-{value}.json']=p
manifest={}
for name,path in inputs.items():
 blob=path.read_bytes();json.loads(blob);(raw/name).write_bytes(blob)
 manifest[name]=dict(path=str(path),sha256=hashlib.sha256(blob).hexdigest())
components=raw/'cfg-components.json'
components.write_bytes(Path('/workspaces/kprog-raw/xlsframe55/cfg-components.json').read_bytes())
for name,path in [('source',source),('components',components),('checker',base/'xlsframe51/check-certificates.py'),('replayer',base/'xlsframe52/replay-certificates.py')]:
 manifest[name]=dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
(raw/'input-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
rows=[]
for name in inputs:rows.extend(json.loads((raw/name).read_text())['candidates'])
(raw/'union-seed.json').write_text(json.dumps(dict(candidates=rows),indent=2)+'\n')
subprocess.run([sys.executable,str(base/'xlsframe52/replay-certificates.py'),'--source',str(source),'--components',str(components),'--known-checker',str(base/'xlsframe51/check-certificates.py'),'--evidence',str(raw/'union-seed.json'),'--output',str(raw/'union-replay.json')],stdin=subprocess.DEVNULL,check=True)
for name in inputs:
 if name=='seed.json':continue
 subprocess.run([sys.executable,'/workspaces/kprog-raw/xlsframe54/inspect-routes.py','--source',str(source),'--input',str(raw/name),'--replay',str(raw/'union-replay.json'),'--output',str(raw/('routes-'+name))],stdin=subprocess.DEVNULL,check=True)
