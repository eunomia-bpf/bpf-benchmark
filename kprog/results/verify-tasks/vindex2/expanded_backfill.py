#!/usr/bin/env python3
"""Associate historical loads with retained objects and recorded load inputs."""
import collections
import csv
import datetime as dt
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import time

D = Path('/workspaces/kprog-raw/vindex2')
OLD = Path('/workspaces/kprog-raw/vindex')
RAW = Path('/workspaces/kprog-raw')
ROOT = Path('/workspaces/repository')
spec = importlib.util.spec_from_file_location('vindex', '/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
S = json.loads((D / 'scout-expanded.json').read_text())
inventory = json.loads((OLD / 'inventory.json').read_text())
ids = S['identities']
bydir = collections.defaultdict(list)
bylog = collections.defaultdict(list)
requests = {}
objects = collections.defaultdict(set)
raw_cache = {}
digest_cache = {}
known = json.loads((RAW / 'acensus2/acensus23/known.json').read_text())


def read(p):
    return json.loads(Path(p).read_text())


def present(p):
    return Path(p).is_file() or Path(str(p) + '.zst').is_file()


def raw_bytes(p):
    p = Path(p)
    if p.exists():
        return p.read_bytes()
    return subprocess.check_output(['zstd', '-dcq', str(p) + '.zst'], stdin=subprocess.DEVNULL)


def raw_sha(p):
    p = str(p)
    if p not in raw_cache:
        raw_cache[p] = hashlib.sha256(raw_bytes(p)).hexdigest()
    return raw_cache[p]


def absolute(p):
    if p.startswith(('repository/', 'kprog-raw/')):
        return '/workspaces/' + p
    return p


def hashes(d):
    h = d.get('files', d.get('files_sha256', d.get('sha256', {})))
    return {absolute(p): value for p, value in h.items() if isinstance(value, str)} if isinstance(h, dict) else {}


for p, d in ids.items():
    bydir[str(Path(p).parent)].append((p, d))

# Read recorded request rows, including the original attach fields.
for p, size, _ in inventory:
    if not p.endswith('.tsv') or size > 3000000:
        continue
    try:
        with Path(p).open() as f:
            first = f.readline()
            if '-post-' in first or not re.match(r'(?:arm64_qemu|x86_|qemu_|[0-9a-z]+_corpus_)', first):
                continue
            f.seek(0)
            for line in f:
                row = line.rstrip('\n').split('\t')
                if len(row) >= 9 and row[2].startswith('post-') and row[5].endswith('metadata.json'):
                    key = row[0] + '-' + row[2]
                    if key in requests and requests[key][5:9] != row[5:9]:
                        raise ValueError('inconsistent recorded request rows: ' + key)
                    requests[key] = row
    except UnicodeError:
        continue
print('request contexts', len(requests), flush=True)

for g in S['generations']:
    p = Path(g['path']).parent
    for name in ('trusted_arm64.bpf.o', 'trusted_sim.bpf.o', 'trusted_x86.bpf.o'):
        obj = p / name
        if present(obj):
            key = (g['data'].get('run', '') + '-' + g['data'].get('post', ''))
            if key not in requests:
                key = p.name
            if key in requests:
                objects[key].add(str(obj))


def associate(log, obj, digest='', proof='', binary=''):
    if str(log).startswith('/') and str(obj).startswith('/'):
        item = dict(obj=str(obj), raw_sha=digest, proof=proof, binary=binary)
        if item not in bylog[str(log)]:
            bylog[str(log)].append(item)


for key, records in known.items():
    for r in records:
        associate(r['log'], r['obj'], r.get('B_sha256', ''), 'known.json: ' + r.get('origin', ''))

for t in S['tables']:
    for r in t['rows']:
        log = r.get('log') or r.get('verifier_log') or r.get('after_log') or ''
        if not log.startswith('/'):
            continue
        obj = r.get('retained_B') or r.get('object') or r.get('obj') or ''
        if not obj.startswith('/'):
            gen = r.get('loaded_gen_json') or r.get('retained_source_gen_json') or r.get('gen_json') or r.get('retained_gen_json') or ''
            if gen.startswith('/'):
                parent = Path(gen).parent
                choices = [p for p in objects.get(r.get('key', r.get('run', '') + '-' + r.get('post', '')), ()) if Path(p).parent == parent]
                if len(choices) == 1:
                    obj = choices[0]
        if obj.startswith('/'):
            associate(log, obj, r.get('loaded_B_sha256') or r.get('B_sha256', ''), t['path'], r.get('verify_b_sha256', ''))


def phase_manifests(lp, key):
    """Explicit phase-named manifests; never choose a generation by recency."""
    parent = lp.parent
    phase = parent.name.removesuffix('-verdicts')
    phases = {phase}
    if phase.endswith('-first'):
        phases.add(phase.removesuffix('-first'))
    if phase == 'verdicts':
        phases.update(('', 'input', 'candidate'))
    names = set()
    for x in phases:
        for suffix in ('-identity.json', '-manifest.json', '-input-identity.json'):
            names.add((x + suffix).lstrip('-'))
    if phase in ('verdicts', 'first'):
        names.update(('manifest.json', 'identity.json', 'input-identity.json', 'source-identity.json'))
    options = []
    for directory in (parent, parent.parent):
        for p, d in bydir.get(str(directory), ()):
            if directory == parent or Path(p).name in names or d.get('phase') in phases:
                if any('/' + key + '/' in n and n.endswith('.bpf.o') for n in hashes(d)):
                    options.append((p, d))
    return options


def binary_evidence(lp, candidates):
    direct = set()
    for p, d in bydir.get(str(lp.parent), ()):
        for field in ('verify_b_sha256', 'verify_b', 'loader_sha256'):
            value = d.get(field)
            if isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value):
                direct.add(value)
    if len(direct) > 1:
        raise ValueError('multiple binary hashes in verdict directory')
    if direct:
        return direct.pop()
    values = {r['binary'] for r in candidates if r.get('binary')}
    extra = json.loads((D / 'extra-binary-evidence.json').read_text()).get(str(lp))
    if extra:
        if extra['binary'] not in Path(extra['checkpoint']).read_text():
            raise ValueError('recorded binary checkpoint changed')
        values.add(extra['binary'])
    for _, manifest in candidates_manifests:
        h = hashes(manifest)
        values.update(value for path, value in h.items() if path.endswith('/verify-b'))
        if manifest.get('verify_b_sha256'):
            values.add(manifest['verify_b_sha256'])
    if len(values) != 1:
        raise ValueError('recorded verify-b binary hash missing or ambiguous')
    return values.pop()


def context_for(key, obj, lp, rec, binary, manifests):
    if key not in requests:
        raise ValueError('recorded request row not found')
    row = requests[key]
    md = read(row[5])
    artpath = Path(obj).with_name('artifacts.json')
    if not artpath.exists():
        # A retained copy can omit artifacts; use another byte-identical copy.
        alternatives = [Path(o).with_name('artifacts.json') for o in objects[key]
                        if Path(o).with_name('artifacts.json').exists() and raw_sha(o) == raw_sha(obj)]
        if not alternatives:
            raise ValueError('artifacts.json for B not found')
        artifacts = [read(p) for p in alternatives]
        if len({a['simulator_program'] for a in artifacts}) != 1:
            raise ValueError('ambiguous program selection')
        art = artifacts[0]
    else:
        art = read(artpath)
    inners = {}
    needs = [m['name'] for m in md['maps'] if m['map_type'] in (12, 13)]
    if needs:
        evidence = []
        # Only an input hash manifest proves which historical inner shape was used.
        for _, manifest in manifests:
            for name, expected in hashes(manifest).items():
                if name.endswith('/' + key + '.json') and '/inner' in name and Path(name).exists():
                    if hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected:
                        evidence.append(read(name))
        if not evidence:
            raise ValueError('historical inner-map shape evidence not found')
        if len({v.serialized(x) for x in evidence}) != 1:
            raise ValueError('historical inner-map shape evidence ambiguous')
        inners = evidence[0]
        if any(n not in inners for n in needs):
            raise ValueError('historical inner-map shape incomplete')
    context = v.request_context(row, art, binary, inners, rec.get('resolved_globals'))
    v.load_inputs(context)
    return context


verdicts = {}
for item in S['verdicts']:
    p = Path(item['path'])
    for log in (p.with_suffix('.log.gz'), p.with_suffix('.log')):
        if log.exists():
            verdicts[str(log)] = item
            break

# Include receipt verdicts that have a log but no per-load JSON copy.
for t in S['tables']:
    for r in t['rows']:
        lp = r.get('log') or r.get('verifier_log') or r.get('after_log') or ''
        status = r.get('status') or r.get('after') or r.get('verdict')
        key = r.get('key') or (r.get('run', '') + '-' + r.get('post', ''))
        if lp.startswith('/') and Path(lp).is_file() and status in ('accepted', 'refused') and key in requests and lp not in verdicts:
            verdicts[lp] = dict(path=t['path'], mtime=Path(lp).stat().st_mtime,
                                 data=dict(key=key, status=status, app=r.get('app', '')))

prior_matched = {r['log'] for r in json.loads((D / 'all-matched.json').read_text())}
unmatched = []
matched = []
started = time.time()
for number, (log, item) in enumerate(sorted(verdicts.items())):
    if log in prior_matched:
        continue
    rec = item['data']
    key = rec['key']
    lp = Path(log)
    if rec.get('retained_from'):
        unmatched.append(dict(log=log, request=key, reason='retained verdict copy; not a new load'))
        continue
    candidates = list(bylog.get(log, ()))
    candidates_manifests = phase_manifests(lp, key)
    for mp, manifest in candidates_manifests:
        for path, expected in hashes(manifest).items():
            if '/' + key + '/' in path and path.endswith('.bpf.o'):
                candidates.append(dict(obj=path, raw_sha=expected, proof=mp, binary=''))
    failures = []
    try:
        binary = binary_evidence(lp, candidates)
    except (ValueError, KeyError) as e:
        binary = None
        failures.append(str(e))
    successful = {}
    if binary:
        for candidate in candidates:
            obj = candidate['obj']
            try:
                if not present(obj):
                    raise ValueError('retained B missing: ' + obj)
                if candidate['raw_sha'] and raw_sha(obj) != candidate['raw_sha']:
                    raise ValueError('retained B no longer matches recorded SHA256')
                context = context_for(key, obj, lp, rec, binary, candidates_manifests)
                if obj not in digest_cache:
                    digest_cache[obj] = v.digest(obj)
                identity = v.identity(obj, context, digest_cache[obj])[0]
                successful[identity] = (candidate, context)
            except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as e:
                failures.append(str(e))
    if len(successful) == 1:
        candidate, context = next(iter(successful.values()))
        obj = candidate['obj']
        result = v.add(obj, context, rec['status'], log,
                       lp.parts[3] if lp.parts[2] == 'kprog-raw' else 'receipt',
                       b_digest=digest_cache[obj])
        matched.append(dict(log=log, request=key, app=context['app'], verdict=rec['status'],
                            object=obj, proof=candidate['proof'], key=result['key']))
    else:
        if len(successful) > 1:
            failures.append('multiple distinct B/context keys associated with this log')
        if not candidates:
            failures.append('no recorded B-to-load association')
        unmatched.append(dict(log=log, request=key, app=rec.get('app', ''),
                              reason='; '.join(sorted(set(failures)))))
    if number % 100 == 0:
        print(number, '/', len(verdicts), 'matched', len(matched), 'unmatched', len(unmatched),
              'seconds', round(time.time() - started), flush=True)
        (D / 'progress.json').write_text(json.dumps(dict(matched=len(matched), unmatched=len(unmatched), total=len(verdicts))))

(D / 'expanded-matched.json').write_text(json.dumps(matched, indent=2) + '\n')
(D / 'expanded-unmatched.json').write_text(json.dumps(unmatched, indent=2) + '\n')
summary = dict(verdict_records=len(verdicts), matched=len(matched), unmatched=len(unmatched),
               requests=len(requests), object_digests=len(digest_cache), seconds=round(time.time() - started),
               by_application=dict(collections.Counter(r['app'] for r in matched)),
               unmatched_reasons=dict(collections.Counter(r['reason'] for r in unmatched)))
(D / 'expanded-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2), flush=True)
