from pathlib import Path
import json, hashlib, tarfile, io, subprocess, sys, struct
from elftools.elf.elffile import ELFFile
R = Path('/workspaces/kprog-raw/atetframe342')
G = Path('/workspaces/kprog-raw/atetframe340/gen')
W = Path('/var/tmp/kprog-worktrees/kprog-atetframe340')
T = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0, str(T))
from vindex import request_context
pass
rows = [s.split('\t') for s in (R / 'requests.tsv').read_text().splitlines()]
verify_hash = hashlib.sha256(Path('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b').read_bytes()).hexdigest()
records = []
pending = []
measurements = {}
(R / 'missing-evidence.json').write_text(json.dumps({'native_counter_sites': json.loads((R / 'frame-evidence.json').read_text()).get('native_counter_sites'), 'action': 'record absent field and continue'}) + '\n')

def call(name, args):
    p = subprocess.run(args, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    (R / name).write_text(p.stdout)
    (R / (name + '.stderr')).write_text(p.stderr)
    return p
for row in rows:
    key = row[0] + '-' + row[2]
    generation = json.loads((G / key / 'gen.json').read_text())
    pass
    with (G / key / 'trusted_arm64.bpf.o').open('rb') as f:
        e = ELFFile(f)
        for sec in e.iter_sections():
            if not int(sec['sh_flags']) & 4:
                continue
            accesses = [(n, o) for n, (op, regs, o, imm) in enumerate(struct.iter_unpack('<BBhi', sec.data())) if op & 7 in (2, 3) and regs & 15 == 10 or (op & 7 == 1 and regs >> 4 == 10)]
            measurements.setdefault(key, {})[sec.name] = dict(instructions=sec.data_size // 8, deepest_direct_access=min([o for n, o in accesses], default=0), first_beyond_512=next((dict(B=n, offset=o) for n, o in accesses if o < -512), None))
(R / 'candidate-frame-measurements.json').write_text(json.dumps(measurements, indent=2) + '\n')
pass
for row in rows:
    key = row[0] + '-' + row[2]
    post = row[2]
    g = G / key
    obj = g / 'trusted_arm64.bpf.o'
    old = Path('/workspaces/kprog-raw/atetframe338/gen/' + key + '/trusted_arm64.bpf.o')
    ctx = request_context(row, json.loads((g / 'artifacts.json').read_text()), verify_hash, json.loads((Path('/workspaces/kprog-raw/verify-arm64-20261202/inner') / (key + '.json')).read_text()))
    cp = R / (post + '.context.json')
    cp.write_text(json.dumps(ctx, indent=2) + '\n')
    comp = call(post + '.bsame.txt', ['python3', str(T / 'bsame.py'), str(old), str(obj)])
    if not comp.stdout.startswith(('same ', 'different:')):
        raise RuntimeError('Bytecode comparison failed: '+comp.stderr)
    claim = call(post + '.claim.json', ['python3', str(T / 'vindex.py'), 'lookup' if comp.stdout.startswith('same') else 'claim', str(obj), str(cp), *([] if comp.stdout.startswith('same') else ['atetframe342'])])
    (R / (post + '.claim.rc')).write_text(str(claim.returncode) + '\n')
    pass
    record = dict(key=key, post=post, comparison=comp.stdout.strip(), claim_exit=claim.returncode, source_commit=json.loads((g / 'gen.json').read_text())['source_commit'], verify_commit=(R / 'source-commit.txt').read_text().strip())
    if claim.returncode == 2:
        raise RuntimeError('Context/index error: ' + claim.stderr)
    if claim.returncode == 0:
        record['retained'] = json.loads(claim.stdout)
    elif claim.returncode == 1 and not comp.stdout.startswith('same'):
        pending.append(row)
    records.append(record)
    with obj.open('rb') as f:
        e = ELFFile(f)
        sections = {}
        for sec in e.iter_sections():
            if not int(sec['sh_flags']) & 4:
                continue
            accesses = [(n, o) for n, (op, regs, o, imm) in enumerate(struct.iter_unpack('<BBhi', sec.data())) if op & 7 in (2, 3) and regs & 15 == 10 or (op & 7 == 1 and regs >> 4 == 10)]
            sections[sec.name] = dict(instructions=sec.data_size // 8, deepest_direct_access=min([o for n, o in accesses], default=0), first_beyond_512=next((dict(B=n, offset=o) for n, o in accesses if o < -512), None))
        measurements[key] = sections
(R / 'candidate-comparisons.json').write_text(json.dumps(records, indent=2) + '\n')
(R / 'candidate-frame-measurements.json').write_text(json.dumps(measurements, indent=2) + '\n')
if not pending:
    print('No reserved loads; inspect candidate-comparisons.json')
    raise SystemExit(0)
phase = 'atetframe342-001'
files = {}

def add(p, name=None):
    p = Path(p)
    files[name or str(p.relative_to('/workspaces'))] = (p.read_bytes(), 493 if p.name == 'verify-b' else 420)
for row in pending:
    key = row[0] + '-' + row[2]
    g = G / key
    for n in ['gen.json', 'artifacts.json', 'trusted_arm64.bpf.o', 'trusted_arm64.proof.o']:
        add(g / n, 'kprog-raw/atetframe342/gen/' + key + '/' + n)
    for p in row[4:6]:
        add(p)
    add(Path('/workspaces/kprog-raw/verify-arm64-20261202/inner') / (key + '.json'))
req = R / (phase + '.tsv')
req.write_text(''.join(('\t'.join(row) + '\n' for row in pending)))
add(req)
add(W / 'kprog/verify/verify_guest.py', 'repository/kprog/verify/verify_guest.py')
add('/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b')
ident = dict(phase=phase, keys=[r[0] + '-' + r[2] for r in pending], files={n: hashlib.sha256(d).hexdigest() for n, (d, m) in files.items()}, records=records)
ip = R / (phase + '-identity.json')
ip.write_text(json.dumps(ident, indent=2) + '\n')
add(ip)
with tarfile.open(R / (phase + '-input.tar.gz'), 'w:gz') as t:
    for name, (data, mode) in files.items():
        m = tarfile.TarInfo(name)
        m.size = len(data)
        m.mode = mode
        t.addfile(m, io.BytesIO(data))
(R / 'jobs.json').write_text(json.dumps([dict(phase=phase, keys=ident['keys'], host=1)]))
(R / 'schedule.done').write_text('complete\n')
with (R / 'load-server.log').open('xb') as log:
    p = subprocess.Popen(['setsid', 'nohup', 'python3', str(R / 'load-server.py')], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
(R / 'load-server.pid').write_text(str(p.pid) + '\n')
relay = Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/atetframe342-1.sh')
pass
relay.write_text('# host: spark1\nset -e\nr=/home/yunwei37/kprog-verify/atetframe342\nmkdir -p "$r"\ncurl -fsS http://10.42.1.20:56843/load.py -o "$r/load.py" < /dev/null\nsetsid nohup python3 "$r/load.py" 1 > "$r/worker.log" 2>&1 < /dev/null &\necho $! > "$r/worker.pid"\ncat "$r/worker.pid" < /dev/null\n')
print('Comparison complete; reserved', len(pending), 'first loads; server', p.pid)
