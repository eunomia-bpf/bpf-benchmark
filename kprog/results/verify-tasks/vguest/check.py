"""Exercise output association using unit B bytes and a loader double (zero kernel loads)."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

runner = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    key = 'unit-post-output'
    g = root / 'gen' / key
    g.mkdir(parents=True)
    (g / 'gen.json').write_text(json.dumps({'status': 'generated'}))
    b = g / 'B.o'
    b.write_bytes(b'unit B one')
    (g / 'artifacts.json').write_text(json.dumps(dict(native_proof_object='unit-proof', simulator_object=str(b), simulator_program='unit-entry')))
    meta = root / 'meta.json'
    meta.write_text(json.dumps(dict(maps=[], prog_type=1)))
    row = ['unit', 'unit', 'post-output', 'unit-entry', 'unit-native', str(meta), '', '0', '0']
    req = root / 'requests.tsv'
    req.write_text(chr(9).join(row) + chr(10))
    loader = root / 'loader'
    loader.write_text(chr(10).join(['#!/usr/bin/env python3', 'import hashlib, pathlib, sys', "print('unit B sha256=' + hashlib.sha256(pathlib.Path(sys.argv[4]).read_bytes()).hexdigest())", 'sys.exit(2)', '']))
    loader.chmod(0o755)
    env = dict(os.environ, VERIFY_B=str(loader))

    def launch(out):
        return subprocess.Popen([sys.executable, str(runner), str(req), str(g.parent), str(out), '2', str(root / 'inner')], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def run(out, ok):
        p = launch(out)
        stdout, stderr = p.communicate()
        assert (p.returncode == 0) == ok, (stdout, stderr)
        return stderr.decode()

    out = root / 'first'
    run(out, True)
    log = out / (key + '.log.gz')
    old = log.read_bytes()
    assert hashlib.sha256(b.read_bytes()).hexdigest() in gzip.decompress(old).decode()
    b.write_bytes(b'unit B two')
    assert 'fresh output directory' in run(out, False)
    assert old == log.read_bytes()
    print('PASS changed B with reused output: explicit failure, original B log preserved')
    fresh = root / 'fresh'
    run(fresh, True)
    assert hashlib.sha256(b.read_bytes()).hexdigest() in gzip.open(fresh / log.name, 'rt').read()
    print('PASS fresh output: log identifies second unit B')
    for name, suffix in [('legacy-json', '.json'), ('legacy-log', '.log.gz')]:
        d = root / name
        d.mkdir()
        (d / (key + suffix)).write_bytes(b'existing')
        assert 'existing guest results' in run(d, False)
    print('PASS legacy result JSON and orphan log are refused')
    d = root / 'interrupted'
    d.mkdir()
    (d / '.verify-guest-run').touch()
    assert 'prior guest invocation' in run(d, False)
    print('PASS interrupted invocation remains reserved')
    d = root / 'concurrent'
    ps = [launch(d), launch(d)]
    for p in ps:
        p.communicate()
    assert sorted(p.returncode for p in ps) == [0, 1]
    print('PASS simultaneous invocations: one writer')
    req.write_text((chr(9).join(row) + chr(10)) * 2)
    assert 'duplicate request' in run(root / 'duplicates', False)
    print('PASS duplicate request rejected before load')
