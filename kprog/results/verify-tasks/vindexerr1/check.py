#!/usr/bin/env python3
"""Isolated index checks. No generation or checker loads."""
import csv
import gzip
import importlib.util
import json
from pathlib import Path
import tempfile

spec = importlib.util.spec_from_file_location('vindex', Path(__file__).with_name('vindex.py'))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
v.digest = lambda obj: 'b' * 64
context = dict(request='unit-post-1', app='unit', prog_type=6, maps=[], globals={},
               inner_shapes={}, expected_attach_type=0, attach_btf_id=0,
               simulator_program='unit', verify_b_sha256='a' * 64)
checks = 0

def check(condition):
    global checks
    assert condition
    checks += 1

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    index = tmp / 'index.tsv'
    log = tmp / 'load.log'
    log.write_text('--- stdout\n--- stderr\nerror: open service simulator: No such file or directory\n')
    check(v.claim('unit.o', context, 'owner', index)['claimed'])
    row = v.add('unit.o', context, 'refused', log, 'owner', index)
    check(row['verdict'] == 'load-error')
    check(not v.read_claims(index))
    check(not v.lookup('unit.o', context, index)['match'])
    check(v.claim('unit.o', context, 'next', index)['claimed'])
    check(not v.claim('unit.o', context, 'next', index)['claimed'])
    check(not v.claim('unit.o', context, 'other', index)['claimed'])
    check(not v.add('unit.o', context, 'refused', log, 'owner', index)['added'])
    # The same key can acquire its first checker verdict after the launch error.
    good = tmp / 'checker.log.gz'
    with gzip.open(good, 'wt') as f:
        f.write('verification time 20 usec\nprocessed 2 insns (limit 16777216)\n')
    check(v.add('unit.o', context, 'refused', good, 'next', index)['verdict'] == 'refused')
    got = v.lookup('unit.o', context, index)
    check(got['match'] and got['log'] == str(good) and got['matching_loads'] == 1)
    check(v.claim('unit.o', context, 'later', index)['match'])
    # A pre-analysis checker refusal still has the kernel's nonempty log.
    early = tmp / 'early.log'
    early.write_text('verifier log capacity=536870912 required=44\ninvalid func info\n')
    check(v.checker_log(early))
    early.write_text('verifier log capacity=536870912 required=0\nerror: permission denied\n')
    check(not v.checker_log(early))
    check(v.add('unit.o', context, 'accepted', log, 'owner', tmp/'error.tsv')['verdict'] == 'load-error')
    accepted = tmp / 'accepted.tsv'
    check(v.add('unit.o', context, 'accepted', good, 'ok', accepted)['verdict'] == 'accepted')
    check(v.lookup('unit.o', context, accepted)['verdict'] == 'accepted')
    check(v.add('unit.o', context, 'load-error', good, 'explicit', tmp/'explicit.tsv')['verdict'] == 'load-error')
    # Genuine conflicting checker verdicts still fail; launch errors do not conflict.
    conflict = tmp / 'conflict.log'
    conflict.write_text('processed 1 insns (limit 16777216)\n')
    v.add('unit.o', context, 'accepted', conflict, 'conflict', index)
    try:
        v.lookup('unit.o', context, index)
    except ValueError as e:
        check('conflicting retained verdicts' in str(e))
    else:
        raise AssertionError('checker conflict was hidden')
    missing = tmp / 'missing.log'
    try:
        v.add('unit.o', context, 'refused', missing, 'missing', index)
    except FileNotFoundError:
        check(True)
    else:
        raise AssertionError('missing log was accepted')
print(f'{checks} isolated checks passed; zero generations; zero checker loads')
