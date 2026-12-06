#!/usr/bin/env python3
"""Compare candidates, reserve unseen bytecode and retain its first verdict."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
RAW = Path('/workspaces/kprog-raw/xtable1')
TOOLS = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools')
sys.path.insert(0, str(TOOLS))
from vindex import request_context

def command(argv, **kwargs):
    return subprocess.run(list(map(str, argv)), stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, **kwargs)

previous = {r['post']: r for r in json.loads(Path('/workspaces/repository/kprog/results/verify-tasks/xrest3/comparisons.json').read_text())}
rows = [line.split('\t') for line in (RAW / 'requests.tsv').read_text().splitlines()]
binary = Path('/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b')
binary_hash = hashlib.sha256(binary.read_bytes()).hexdigest()
out = RAW / 'load-001'
inner = RAW / 'inner'
inner.mkdir(exist_ok=True)
records, reserved = [], []
for row in rows:
    key = row[0] + '-' + row[2]
    generated = RAW / 'gen' / key
    gen = json.loads((generated / 'gen.json').read_text())
    rec = dict(post=row[2], generation=gen, key=key)
    records.append(rec)
    if gen['status'] != 'generated':
        rec.update(action='generation error')
        continue
    obj = generated / 'trusted_x86.bpf.o'
    old = Path(previous[row[2]]['object'])
    comparison = command(['python3', TOOLS / 'bsame.py', old, obj])
    rec.update(object=str(obj), previous_B=str(old), comparison=comparison.stdout.strip())
    if comparison.stdout.startswith('same '):
        rec.update(action='same; retained', verdict=previous[row[2]]['verdict'], log=previous[row[2]]['log'])
        continue
    if not comparison.stdout.startswith('different:'):
        raise RuntimeError('comparison failed: ' + row[2] + comparison.stderr[:200])
    old_context = json.loads((RAW / (row[2] + '-old-context.json')).read_text())
    context = request_context(row, json.loads((generated / 'artifacts.json').read_text()),
                              binary_hash, old_context['inner_shapes'])
    ctx = RAW / (row[2] + '-context.json')
    ctx.write_text(json.dumps(context, indent=2) + '\n')
    (inner / (key + '.json')).write_text(json.dumps(context['inner_shapes']))
    claim = command(['python3', TOOLS / 'vindex.py', 'claim', obj, ctx, 'xtable1'])
    rec.update(context=str(ctx), claim_exit=claim.returncode, claim=claim.stdout.strip())
    if claim.returncode == 1:
        rec.update(action='reserved by this call')
        reserved.append((row, rec))
    elif claim.returncode == 0:
        retained = json.loads(claim.stdout)
        rec.update(action='retained', verdict=retained['verdict'], log=retained['log'])
    elif claim.returncode == 3:
        rec.update(action='busy')
    else:
        raise RuntimeError('claim error: ' + row[2] + claim.stderr[:200])
(RAW / 'comparisons.json').write_text(json.dumps(records, indent=2) + '\n')
if reserved:
    request_file = RAW / 'load-requests.tsv'
    request_file.write_text(''.join('\t'.join(row) + '\n' for row, _ in reserved))
    env = dict(os.environ, REQ=str(request_file), INNER=str(inner), CPUS='8-11')
    with (RAW / 'guest.log').open('w') as log:
        loaded = subprocess.run(['bash', str(ROOT / 'kprog/verify/run_guest.sh'),
                                 str(len(reserved)), str(RAW / 'gen'), str(out)],
                                env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
    (RAW / 'guest-exit.json').write_text(json.dumps(dict(returncode=loaded.returncode)))
    for row, rec in reserved:
        result = json.loads((out / (rec['key'] + '.json')).read_text())
        log = out / (rec['key'] + '.log.gz')
        rec.update(verdict=result['status'], log=str(log), result=result)
        if result['status'] not in ('accepted', 'refused'):
            raise RuntimeError('load has no verifier verdict: ' + row[2])
        added = command(['python3', TOOLS / 'vindex.py', 'add', rec['object'],
                         rec['context'], result['status'], log, 'xtable1'], check=True)
        rec.update(index_add=added.stdout.strip())
        (RAW / 'comparisons.json').write_text(json.dumps(records, indent=2) + '\n')
    summary = command(['python3', TOOLS / 'vlog.py'] + [r['log'] for _, r in reserved], check=True)
    (RAW / 'vlog.txt').write_text(summary.stdout)
(RAW / 'comparisons.json').write_text(json.dumps(records, indent=2) + '\n')
(RAW / 'loads.done').write_text('done\n')
for rec in records:
    print(rec['post'], rec['action'], rec.get('verdict', '-'))
