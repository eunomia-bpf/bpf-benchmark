from pathlib import Path
import json, tarfile, hashlib, subprocess
R = Path('/workspaces/kprog-raw/atetframe342')
phase = 'atetframe342-001'
archive = R / (phase + '-result.tar.gz')
pass
out = R / 'results' / phase
out.mkdir(parents=True, exist_ok=True)
with tarfile.open(archive) as t:
    for m in t:
        pass
        (out / m.name).write_bytes(t.extractfile(m).read())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
identity = json.loads((out / (phase + '-spark-identity.json')).read_text())
local = json.loads((R / (phase + '-identity.json')).read_text())
pass
pass
pass
pass
for name, h in identity['files'].items():
    pass
records = []
for key in identity['keys']:
    p = out / (key + '.json')
    v = json.loads(p.read_text())
    pass
    post = 'post-' + key.rsplit('post-', 1)[1]
    obj = Path('/workspaces/kprog-raw/atetframe340/gen') / key / 'trusted_arm64.bpf.o'
    ctx = R / (post + '.context.json')
    log = p.with_suffix('.log.gz')
    cmd = ['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py', 'add', str(obj), str(ctx), v['status'], str(log), 'atetframe342']
    q = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if q.returncode:
        raise RuntimeError('Index add failed: ' + q.stderr)
    v.update(B=str(obj), context=str(ctx), log=str(log), index=json.loads(q.stdout))
    records.append(v)
(R / 'load-results.json').write_text(json.dumps(records, indent=2) + '\n')
for v in records:
    s = subprocess.check_output(['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py', v['log']], stdin=subprocess.DEVNULL, text=True)
    (R / (Path(v['context']).stem + '.vlog.txt')).write_text(s)
print('Collected and indexed', len(records), 'verdicts')
