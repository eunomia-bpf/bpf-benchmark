#!/usr/bin/env python3
"""Exercise cache misses, load-context separation and concurrent index writes."""
import copy
import csv
import importlib.util
import json
import multiprocessing
import os
from pathlib import Path
import subprocess
import tempfile

TOOL = '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py'
spec = importlib.util.spec_from_file_location('vindex', TOOL)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
row = next(l.split('\t') for l in Path('/workspaces/kprog-raw/amisc/requests.tsv').read_text().splitlines()
           if 'post-BxGDlf' in l)
obj = Path('/workspaces/kprog-raw/amisc/gen') / (row[0] + '-' + row[2]) / 'trusted_arm64.bpf.o'
context = v.request_context(row, json.loads(obj.with_name('artifacts.json').read_text()), 'a' * 64, {})


def writer(args):
    idx, log, n = args
    return v.add(obj, context, 'accepted', log, 'unit-' + str(n), index=idx)['added']


with tempfile.TemporaryDirectory(prefix='vindex-check-', dir='/workspaces/kprog-raw/vindex') as tmp:
    d = Path(tmp)
    idx = d / 'index.tsv'
    log = d / 'unit.log'
    log.write_text('isolated test observation\n')
    assert not v.lookup(obj, context, idx)['match']
    assert v.add(obj, context, 'accepted', log, 'unit', idx)['added']
    assert not v.add(obj, context, 'accepted', log, 'unit', idx)['added']
    assert v.lookup(obj, dict(context, request='other-request'), idx)['match']
    mutations = []
    for field in ('prog_type', 'expected_attach_type', 'attach_btf_id'):
        c = copy.deepcopy(context)
        c[field] = int(c[field]) + 1
        mutations.append(c)
    mutations += [dict(context, verify_b_sha256='b' * 64), dict(context, simulator_program='other')]
    for field in v.MAP_FIELDS + ('value_offset',):
        c = copy.deepcopy(context)
        c['maps'][0][field] = int(c['maps'][0].get(field) or 0) + 1
        mutations.append(c)
    c = copy.deepcopy(context)
    c['globals']['with_debug_output'] = '01000000'
    mutations.append(c)
    assert all(not v.lookup(obj, c, idx)['match'] for c in mutations)
    c = copy.deepcopy(context)
    c['maps'].reverse()
    assert v.lookup(obj, c, idx)['match']
    c = copy.deepcopy(context)
    c['maps'] = [dict(name='outer', map_type=12, key_size=4, value_size=4, max_entries=1, map_flags=0)]
    c['inner_shapes'] = dict(outer=dict(map_type=2, key_size=4, value_size=32, max_entries=2, map_flags=0))
    a = v.identity(obj, c)[0]
    c['inner_shapes']['outer']['value_size'] += 1
    assert a != v.identity(obj, c)[0]
    del c['inner_shapes']['outer']
    try:
        v.identity(obj, c)
        raise AssertionError('missing inner shape must fail')
    except KeyError:
        pass
    compressed = d / 'compressed.o'
    subprocess.run(['zstd', '-q', str(obj), '-o', str(compressed) + '.zst'], check=True,
                   stdin=subprocess.DEVNULL)
    assert v.digest(compressed) == v.digest(obj)
    with multiprocessing.Pool(6) as pool:
        # All writers race to record the same observation: exactly one row remains.
        assert not any(pool.map(writer, [(idx, log, n) for n in range(12)]))
        jobs = []
        for n in range(12):
            p = d / ('unit-' + str(n) + '.log')
            p.write_text('isolated concurrent observation\n')
            jobs.append((idx, p, n))
        assert all(pool.map(writer, jobs))
    with idx.open() as f:
        records = list(csv.DictReader(f, delimiter='\t'))
    assert len(records) == 13 and v.lookup(obj, context, idx)['matching_loads'] == 13
    ctxfile = d / 'context.json'
    ctxfile.write_text(json.dumps(context))
    env = dict(os.environ, VINDEX_FILE=str(idx))
    cli = subprocess.run(['python3', TOOL, 'lookup', str(obj), str(ctxfile)], env=env,
                         stdin=subprocess.DEVNULL, capture_output=True, text=True)
    assert cli.returncode == 0 and json.loads(cli.stdout)['matching_loads'] == 13
    ctxfile.write_text('[]')
    cli = subprocess.run(['python3', TOOL, 'lookup', str(obj), str(ctxfile)], env=env,
                         stdin=subprocess.DEVNULL, capture_output=True, text=True)
    assert cli.returncode == 2 and 'vindex:' in cli.stderr
    badlog = d / 'conflict.log'
    badlog.write_text('isolated conflicting observation\n')
    v.add(obj, context, 'refused', badlog, 'unit', idx)
    try:
        v.lookup(obj, context, idx)
        raise AssertionError('contradictory observations must fail')
    except ValueError as e:
        assert 'conflicting retained verdicts' in str(e)
print('PASS: canonical/compressed identity, cross-request reuse, context separation, missing inner shape, '
      'concurrent append/deduplication, conflicting observations; zero B loads')
