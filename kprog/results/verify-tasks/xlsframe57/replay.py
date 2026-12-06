"""Snapshot current source-route evidence and replay distinct exclusions."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

raw = Path('/workspaces/kprog-raw/xlsframe57')
base = Path('/workspaces/repository/kprog/results/verify-tasks')
source = Path('/var/tmp/kprog-tmp/xlsframe51/ir.json')
inputs = {'seed.json': Path('/workspaces/kprog-raw/xlsframe56/union-seed.json'),
          'predecessor-checkpoint.json': Path('/workspaces/kprog-raw/xlsframe51/frontier-paths.json')}
for value in [-88, -80, -224, -192, -172]:
    inputs[f'frontier-{value}.json'] = Path(f'/workspaces/kprog-raw/xlsframe56/frontier-{value}.json')
manifest = {}
rows = []
for name, path in inputs.items():
    blob = path.read_bytes()
    data = json.loads(blob)
    (raw / name).write_bytes(blob)
    rows.extend(data['candidates'])
    manifest[name] = dict(path=str(path), sha256=hashlib.sha256(blob).hexdigest())
components = Path('/workspaces/kprog-raw/xlsframe56/cfg-components.json')
for name, path in [('source', source), ('components', components),
                   ('checker', base/'xlsframe51/check-certificates.py'),
                   ('replayer', base/'xlsframe52/replay-certificates.py'),
                   ('inspector', Path('/workspaces/kprog-raw/xlsframe56/inspect-routes.py'))]:
    manifest[name] = dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
(raw/'input-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
(raw/'union-seed.json').write_text(json.dumps(dict(candidates=rows), indent=2)+'\n')
subprocess.run([sys.executable, str(base/'xlsframe52/replay-certificates.py'),
                '--source', str(source), '--components', str(components),
                '--known-checker', str(base/'xlsframe51/check-certificates.py'),
                '--evidence', str(raw/'union-seed.json'), '--output', str(raw/'union-replay.json')],
               stdin=subprocess.DEVNULL, check=True)
summary = []
for name in inputs:
    if name == 'seed.json':
        continue
    out = raw/('routes-'+name)
    subprocess.run([sys.executable, '/workspaces/kprog-raw/xlsframe56/inspect-routes.py',
                    '--source', str(source), '--input', str(raw/name),
                    '--replay', str(raw/'union-replay.json'), '--output', str(out)],
                   stdin=subprocess.DEVNULL, check=True)
    routes = json.loads(out.read_text())['routes']
    summary.append(dict(input=name, routes=len(routes), infeasible=len(routes),
                        last=[dict(C=r['C_value'], blocks=r['route_blocks'],
                                   visited=r['visited'], edges=r['certificate_edges'],
                                   core=r['core'], phi_selections=r['phi_selections'])
                              for r in routes[-1:]]))
(raw/'route-summary.json').write_text(json.dumps(summary, indent=2)+'\n')
