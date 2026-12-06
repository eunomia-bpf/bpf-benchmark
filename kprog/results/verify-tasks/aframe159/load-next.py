from pathlib import Path
import subprocess, json, hashlib, re
R = Path('/workspaces/kprog-raw/aframe159')
request = 'arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY'
assert (R / 'generation.rc').read_text().strip() == '0'
obj = R / 'gen' / request / 'trusted_arm64.bpf.o'
old = Path('/workspaces/kprog-raw/aframe157/gen') / request / 'trusted_arm64.bpf.o'
def record(name, command):
    p = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    (R / name).write_text(p.stdout)
    (R / (name + '.stderr')).write_text(p.stderr)
    return p
p = record('bsame.txt', ['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py', str(old), str(obj)])
assert p.returncode in (0, 1), p.stderr
if p.stdout.startswith('same'):
    action = 'drop'
else:
    assert p.stdout.startswith('different:'), p.stdout
    q = record('lookup.json', ['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
                             'lookup', str(obj), str(R / 'context.json')])
    p = record('claim.json', ['python3', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py',
                            'claim', str(obj), str(R / 'context.json'), 'aframe159'])
    (R / 'claim.rc').write_text(str(p.returncode) + '\n')
    assert p.returncode in (0, 1, 3), (p.returncode, p.stderr)
    action = 'land' if p.returncode == 0 and json.loads(p.stdout).get('verdict') == 'accepted' else 'drop'
    if p.returncode == 1:
        subprocess.run(['python3', str(R / 'package.py'), 'current', '159'], check=True, stdin=subprocess.DEVNULL)
        s = (R / 'load-driver.template.py').read_text()
        s = re.sub(r'^EXPECTED_SHA=.*$', 'EXPECTED_SHA=' + repr(hashlib.sha256(obj.read_bytes()).hexdigest()), s, count=1, flags=re.M)
        (R / 'load-driver.py').write_text(s)
        with (R / 'load-server.log').open('xb') as f:
            server = subprocess.Popen(['setsid', 'nohup', 'python3', str(R / 'load-server.py')],
                                      stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        (R / 'load-server.pid').write_text(str(server.pid) + '\n')
        relay = Path('/workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/aframe159-1.sh')
        assert not relay.exists()
        relay.write_text('''# host: spark1
set -e
r=/home/yunwei37/kprog-verify/aframe159-load
mkdir -p "$r/ws"
curl -fsS http://10.42.1.21:19959/batch-159.tar.gz -o "$r/batch-159.tar.gz" < /dev/null
tar -xzf "$r/batch-159.tar.gz" -C "$r/ws" < /dev/null
curl -fsS http://10.42.1.21:19959/load-driver.py -o "$r/load-driver.py" < /dev/null
setsid nohup python3 "$r/load-driver.py" > "$r/driver.log" 2>&1 < /dev/null &
echo $! > "$r/driver.pid"
cat "$r/driver.pid" < /dev/null
''')
        print('reserved; first load queued; upload server', server.pid)
        raise SystemExit(0)
(R / 'retained-action.txt').write_text(action + '\n')
print('No new load; action:', action)
