#!/usr/bin/env python3
"""Retained stock-verifier verdicts, keyed by canonical B and actual load inputs.

lookup B.o CONTEXT.json: JSON match, exit 0; miss, exit 1; error, exit 2.
claim B.o CONTEXT.json TASK: retained 0; reserved by this call 1; busy 3; error 2.
add B.o CONTEXT.json accepted|refused|load-error LOG TASK: append an observation.
Logs without checker evidence are stored as load-error and never reused as verdicts.
CONTEXT has request, app, prog_type, maps, globals, inner_shapes,
expected_attach_type, attach_btf_id, simulator_program, verify_b_sha256.
Use request_context(row, artifacts, verify_b_sha256, inner_shapes, resolved_globals)
to construct it from a requests.tsv row and the inputs used by verify_guest.py.
VINDEX_FILE overrides the default index for isolated checks.
"""
import argparse
import csv
import datetime as dt
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

INDEX = Path('/workspaces/kprog-raw/coordinator/vindex.tsv')
BSAME = Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py')
FIELDS = ['key', 'B_digest', 'context_digest', 'verdict', 'log', 'request',
          'task', 'time', 'object', 'context']
MAP_FIELDS = ('map_type', 'key_size', 'value_size', 'max_entries', 'map_flags')


def serialized(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def sha(value):
    return hashlib.sha256(value).hexdigest()


def request_context(row, artifacts, verify_b_sha256, inner_shapes, resolved_globals=None):
    md = json.loads(Path(row[5]).read_text())
    return dict(request=row[0] + '-' + row[2], app=row[1], prog_type=md['prog_type'],
                maps=md['maps'], globals=dict(md.get('globals', {}), **(resolved_globals or {})),
                inner_shapes=inner_shapes, expected_attach_type=int(row[7] or 0),
                attach_btf_id=int(row[8] or 0), simulator_program=artifacts['simulator_program'],
                verify_b_sha256=verify_b_sha256)


def load_inputs(context):
    """Mirror verify_guest.py map creation, including only globals actually written."""
    binary_hash = context['verify_b_sha256']
    if not re.fullmatch('[0-9a-f]{64}', binary_hash):
        raise ValueError('verify_b_sha256 must identify the binary used for this load')
    if not context['request'] or not context['simulator_program']:
        raise ValueError('request and simulator_program are required')
    globals_ = context['globals']
    inner = context['inner_shapes']
    maps = []
    names = set()

    def shape(m, name, with_globals):
        out = {k: int(m[k]) for k in MAP_FIELDS}
        offset = m.get('value_offset')
        out['value_offset'] = None if offset is None else int(offset)
        if out['map_type'] in (12, 13):
            out['inner'] = shape(inner[name], 'inner', False)
        if with_globals and out['map_type'] == 2 and offset is not None:
            if name == 'LINUX_KERNEL_VERSION' and name not in globals_:
                raise ValueError('LINUX_KERNEL_VERSION needs its resolved value from the guest')
            if name in globals_:
                out['initial_value'] = bytes.fromhex(globals_[name]).hex()
        return out

    for m in context['maps']:
        name = m['name']
        if name in names:
            raise ValueError('duplicate map name: ' + name)
        names.add(name)
        maps.append(dict(name=name, **shape(m, name, True)))
    return dict(prog_type=int(context['prog_type']), maps=sorted(maps, key=lambda m: m['name']),
                expected_attach_type=int(context['expected_attach_type']),
                attach_btf_id=int(context['attach_btf_id']),
                simulator_program=context['simulator_program'], verify_b_sha256=binary_hash)


def digest(obj):
    # bsame also resolves a retained X.o to X.o.zst.
    output = subprocess.check_output([sys.executable, str(BSAME), '--digest', str(obj)],
                                     stdin=subprocess.DEVNULL, text=True)
    value = output.split()[0]
    if not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('unexpected bsame digest output')
    return value


def identity(obj, context, b_digest=None):
    b_digest = b_digest or digest(obj)
    c_digest = sha(serialized(load_inputs(context)).encode())
    return sha((b_digest + ':' + c_digest).encode()), b_digest, c_digest


def read_rows(stream):
    stream.seek(0)
    reader = csv.DictReader(stream, delimiter='\t')
    if reader.fieldnames is not None and reader.fieldnames != FIELDS:
        raise ValueError('index header differs from vindex schema')
    rows = list(reader)
    if any(set(r) != set(FIELDS) or any(v is None for v in r.values()) for r in rows):
        raise ValueError('incomplete index row')
    return rows


def retained(rows, key):
    rows = [r for r in rows if r['key'] == key and r['verdict'] in ('accepted', 'refused')]
    if not rows:
        return dict(match=False, key=key)
    if len({r['verdict'] for r in rows}) != 1:
        raise ValueError('conflicting retained verdicts for key ' + key)
    first = min(rows, key=lambda r: (r['time'], r['log']))
    return dict(first, match=True, matching_loads=len(rows))


def lookup(obj, context, index=None):
    index = Path(index or os.environ.get('VINDEX_FILE', INDEX))
    key, _, _ = identity(obj, context)
    if not index.exists():
        return dict(match=False, key=key)
    with index.open() as f:
        fcntl.flock(f, fcntl.LOCK_SH)
        return retained(read_rows(f), key)


def claims_path(index):
    return Path(str(index) + '.claims.json')


def read_claims(index):
    path = claims_path(index)
    claims = json.loads(path.read_text()) if path.exists() else {}
    if not isinstance(claims, dict) or any(
            not isinstance(r, dict) or r.get('key') != k or not r.get('task') or not r.get('time')
            for k, r in claims.items()):
        raise ValueError('invalid claims file')
    return claims


def write_claims(index, claims):
    # The index inode stays stable: lookup, claim and add lock that same inode.
    path = claims_path(index)
    temp = Path(str(path) + '.' + str(os.getpid()) + '.tmp')
    try:
        with temp.open('w') as f:
            f.write(serialized(claims) + chr(10))
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
        fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        temp.unlink(missing_ok=True)


def claim(obj, context, task, index=None):
    if not task or not task.strip():
        raise ValueError('task is required')
    index = Path(index or os.environ.get('VINDEX_FILE', INDEX))
    key, _, _ = identity(obj, context)
    index.parent.mkdir(parents=True, exist_ok=True)
    with index.open('a+', newline='') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        result = retained(read_rows(f), key)
        if result['match']:
            return result
        claims = read_claims(index)
        if key in claims:
            return dict(claims[key], match=False, claimed=False)
        record = dict(key=key, task=task, request=context['request'],
                      time=dt.datetime.now(dt.timezone.utc).isoformat())
        claims[key] = record
        write_claims(index, claims)
        return dict(record, match=False, claimed=True)


def release_claim(index, key):
    # Caller holds the exclusive index lock; the observation has already been fsynced.
    claims = read_claims(index)
    if key in claims:
        del claims[key]
        write_claims(index, claims)


def checker_log(log):
    """Recognize checker output, including refusals before instruction analysis."""
    opener = gzip.open if log.suffix == '.gz' else open
    with opener(log, 'rt', errors='replace') as stream:
        for line in stream:
            if re.match(r'^(verification time \d+ usec|processed \d+ insns|\d+: \([0-9a-f]{2}\))', line):
                return True
            # verify-b reports the kernel's log size even for early checker refusals.
            match = re.match(r'^verifier log capacity=\d+ required=(\d+)', line)
            if match and int(match[1]) > 1:
                return True
    return False


def add(obj, context, verdict, log, task, index=None, b_digest=None, timestamp=None):
    if verdict not in ('accepted', 'refused', 'load-error'):
        raise ValueError('expected accepted, refused or load-error')
    log = Path(log)
    if not log.is_file():
        raise FileNotFoundError(log)
    if verdict != 'load-error' and not checker_log(log):
        verdict = 'load-error'
    key, bd, cd = identity(obj, context, b_digest)
    row = dict(key=key, B_digest=bd, context_digest=cd, verdict=verdict,
               log=str(log.resolve()), request=context['request'], task=task,
               time=timestamp or dt.datetime.fromtimestamp(log.stat().st_mtime, dt.timezone.utc).isoformat(),
               object=str(Path(obj).absolute()), context=serialized(context))
    index = Path(index or os.environ.get('VINDEX_FILE', INDEX))
    index.parent.mkdir(parents=True, exist_ok=True)
    with index.open('a+', newline='') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        rows = read_rows(f)
        for old in rows:
            if (old['key'], old['log'], old['request']) == (key, row['log'], row['request']):
                if old['verdict'] != verdict:
                    raise ValueError('this retained load already has a different verdict')
                release_claim(index, key)
                return dict(old, added=False)
        f.seek(0, os.SEEK_END)
        writer = csv.DictWriter(f, FIELDS, delimiter='\t', lineterminator='\n')
        if not rows and f.tell() == 0:
            writer.writeheader()
        writer.writerow(row)
        f.flush()
        os.fsync(f.fileno())
        release_claim(index, key)
    return dict(row, added=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('lookup', 'claim', 'add'):
        p = sub.add_parser(name)
        p.add_argument('object')
        p.add_argument('context', help='JSON file with the actual load context')
        if name == 'claim':
            p.add_argument('task')
        if name == 'add':
            p.add_argument('verdict', choices=('accepted', 'refused', 'load-error'))
            p.add_argument('log')
            p.add_argument('task')
    a = parser.parse_args()
    try:
        context = json.loads(Path(a.context).read_text())
        if a.command == 'lookup':
            result = lookup(a.object, context)
            print(serialized(result))
            return 0 if result['match'] else 1
        if a.command == 'claim':
            result = claim(a.object, context, a.task)
            print(serialized(result))
            return 0 if result['match'] else 1 if result['claimed'] else 3
        print(serialized(add(a.object, context, a.verdict, a.log, a.task)))
        return 0
    except (OSError, EOFError, ValueError, TypeError, KeyError, csv.Error, subprocess.CalledProcessError) as e:
        print('vindex: ' + str(e), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
