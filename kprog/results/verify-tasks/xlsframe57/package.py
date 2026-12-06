"""Retain the task's source-proof evidence and small reproducible summaries."""
import gzip
import hashlib
import json
from pathlib import Path

raw = Path('/workspaces/kprog-raw/xlsframe57')
out = Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe57')
out.mkdir(parents=True, exist_ok=True)
copies = ['replay.py', 'batch-scalars.py', 'guard-batches.py', 'local-edge-batches.py', 'package.py', 'input-manifest.json',
          'route-summary.json', 'replay.log', 'scalar-batches.log', 'guard-batches.log', 'local-edge-batches.log',
          'local-scope-checks.json', 'processes.txt']
for name in copies:
    (out/name).write_bytes((raw/name).read_bytes())
large = ['union-seed.json', 'union-replay.json', 'union-replay.single-checks.json',
         'union-replay.single-input.json', 'scalar-batches.json', 'guard-batches.json',
         'obligation-inventory.json', 'contradiction-batches.json', 'local-edge-batches.json', 'predecessor-checkpoint.json']
large += [f'frontier-{v}.json' for v in [-88, -80, -224, -192, -172]]
large += [p.name for p in raw.glob('routes-*.json')]
manifest = {}
for name in large:
    path = raw/name
    if not path.exists():
        continue
    blob = path.read_bytes()
    (out/(name+'.gz')).write_bytes(gzip.compress(blob, mtime=0))
    manifest[name] = dict(sha256=hashlib.sha256(blob).hexdigest(), bytes=len(blob))
(out/'artifact-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
prior = Path('/workspaces/repository/kprog/results/verify-tasks/xlsframe56/retained-instruction.json')
(out/prior.name).write_bytes(prior.read_bytes())
print(json.dumps(dict(receipt=str(out), artifacts=len(list(out.iterdir())),
                      compressed_input_bytes=sum(v['bytes'] for v in manifest.values()))))
