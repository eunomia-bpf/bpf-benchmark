from pathlib import Path
import json, subprocess, hashlib, tarfile
R = Path('/workspaces/kprog-raw/aframe318')
phase = 'aframe318-000'
out = R / 'results' / phase
out.mkdir(parents=True, exist_ok=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
with tarfile.open(R / (phase + '-result.tar.gz')) as t:
    for m in t:
        pass
        (out / m.name).write_bytes(t.extractfile(m).read())
ident = json.loads((out / (phase + '-spark-identity.json')).read_text())
local = json.loads((R / (phase + '-identity.json')).read_text())
pass
pass
pass
pass
for n, h in ident['files'].items():
    pass
key = local['keys'][0]
v = json.loads((out / (key + '.json')).read_text())
pass
B = Path('/workspaces/kprog-raw/aframe318/generated') / key / 'trusted_arm64.bpf.o'
log = out / (key + '.log.gz')
p = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py', 'add', str(B), str(R / 'context.json'), v['status'], str(log), 'aframe318'], stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
(R / 'indexed-verdict.json').write_text(p.stdout)
print(v['status'], flush=True)
p = subprocess.run(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py', str(log)], stdin=subprocess.DEVNULL, capture_output=True, text=True, check=True)
(R / 'vlog.txt').write_text(p.stdout)
parts = p.stdout.strip().split('\t')
print(' '.join((parts[i] for i in (1, 2, 4) if i < len(parts))))
