from pathlib import Path
import sys, subprocess, json, hashlib, tarfile, io
R = Path('/workspaces/kprog-raw/aframe322')
W = Path('/var/tmp/kprog-worktrees/kprog-aframe322')
T = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0, str(T))
from vindex import request_context
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
row = R.joinpath('requests.tsv').read_text().strip('\n').split('\t')
key = row[0] + '-' + row[2]
d = Path('/workspaces/kprog-raw/aframe322/generated') / key
G = json.loads((d / 'gen.json').read_text())
pass
pass
pass
checks = json.loads((R / 'generated-checks.json').read_text())
old = json.loads((R / 'prior-index-record.json').read_text())
B = d / 'trusted_arm64.bpf.o'
p = subprocess.run(['python3', str(T / 'bsame.py'), str(Path('/workspaces/kprog-raw/aframe315/generated') / key / 'trusted_arm64.bpf.o'), str(B)], capture_output=True, text=True, stdin=subprocess.DEVNULL, check=True)
comparison = p.stdout.strip()
(R / 'comparison.txt').write_text(comparison + '\n')
print('comparison', comparison, flush=True)
if checks['rounded_chain'] > 512:
    (R / 'frame-precheck.json').write_text(json.dumps(dict(status='above frame limit; unloaded', **checks), indent=2) + '\n')
    print('frame limit; unloaded', flush=True)
    sys.exit(0)
if comparison.startswith('same '):
    (R / 'reuse.json').write_text(json.dumps(old, indent=2) + '\n')
    sys.exit(0)
ctx0 = json.loads(old['context'])
art = json.loads((d / 'artifacts.json').read_text())
binary = Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
ctx = request_context(row, art, sha(binary), ctx0['inner_shapes'], ctx0['globals'])
cp = R / 'context.json'
cp.write_text(json.dumps(ctx, indent=2) + '\n')
p = subprocess.run(['python3', str(T / 'vindex.py'), 'claim', str(B), str(cp), 'aframe322'], capture_output=True, text=True, stdin=subprocess.DEVNULL)
(R / 'claim.json').write_text(json.dumps(dict(rc=p.returncode, stdout=p.stdout, stderr=p.stderr), indent=2) + '\n')
print('claim', p.returncode, p.stdout.strip(), flush=True)
if p.returncode != 1:
    sys.exit(0)
pass
phase = 'aframe322-000'
files = {}

def add(p, name=None):
    p = Path(p)
    files[name or str(p.relative_to('/workspaces'))] = (p.read_bytes(), 493 if p.name == 'verify-b' else 420)
for n in ['gen.json', 'trusted_arm64.bpf.o', 'trusted_arm64.proof.o']:
    add(d / n, 'kprog-raw/aframe322/generated/' + key + '/' + n)
transfer_art = dict(art)
for field, filename in [('simulator_object', 'trusted_arm64.bpf.o'), ('native_proof_object', 'trusted_arm64.proof.o')]:
    transfer_art[field] = '/workspaces/kprog-raw/aframe322/generated/' + key + '/' + filename
files['kprog-raw/aframe322/generated/' + key + '/artifacts.json'] = (json.dumps(transfer_art).encode(), 420)
for n in row[4:6]:
    add(n)
inner = R / 'inner.json'
inner.write_text(json.dumps(ctx0['inner_shapes']) + '\n')
add(inner, 'kprog-raw/verify-arm64-20261202/inner/' + key + '.json')
req = R / (phase + '.tsv')
req.write_text('\t'.join(row) + '\n')
add(req)
files['repository/kprog/verify/verify_guest.py'] = (subprocess.check_output(['git', '-C', '/workspaces/repository', 'show', G['source_commit'] + ':kprog/verify/verify_guest.py'], stdin=subprocess.DEVNULL), 420)
add(binary)
ident = dict(phase=phase, keys=[key], source_commit=G['source_commit'], verify_commit=G['source_commit'], verify_guest_sha256=hashlib.sha256(files['repository/kprog/verify/verify_guest.py'][0]).hexdigest(), files={n: hashlib.sha256(data).hexdigest() for n, (data, m) in files.items()})
ip = R / (phase + '-identity.json')
ip.write_text(json.dumps(ident, indent=2) + '\n')
add(ip)
with tarfile.open(R / (phase + '-input.tar.gz'), 'w:gz') as t:
    for name, (data, mode) in files.items():
        m = tarfile.TarInfo(name)
        m.size = len(data)
        m.mode = mode
        t.addfile(m, io.BytesIO(data))
(R / 'jobs.json').write_text(json.dumps([dict(phase=phase, keys=[key], host=1)], indent=2) + '\n')
(R / 'schedule.done').write_text('complete\n')
print('packaged', key, 'source', G['source_commit'], flush=True)
